import chromadb
import csv
import json
from openai import OpenAI
from typing import List, Dict
from pathlib import Path

COLLECTION_NAME = "Your_Collection_Name" 
OPENAI_API_KEY = "Your_API_Key" 
OUTPUT_CSV_FILE = "health_data_accessibility_report.csv"
OUTPUT_JSON_FILE = "health_data_accessibility_report.json"

# Initialize clients
chroma_client = chromadb.PersistentClient()
collection = chroma_client.get_collection(COLLECTION_NAME)
openai_client = OpenAI(api_key=OPENAI_API_KEY)

def analyze_with_openai(document_text: str, url: str) -> Dict:
    """Analyze document content using OpenAI's API"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a data analyst specialized in health data accessibility. "
                        "Extract key information from scraped company websites to create a CSV functioning as a structured report about a company. "
                        "Focus on: services provided, data types, transparency, access methods, "
                        "legal restrictions, and storage practices."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        
                        f"Analyze this company's health data practices from their website:\n\n"
                        f"URL: {url}\n"
                        f"Content:\n{document_text}\n\n"
                        "Return the output as a valid JSON object with the following keys (do not return any explanation or formatting text):"
                        "Provide a structured analysis with these exact fields:\n"
                        "1. Company Name – Extract from the content; if unavailable, use the domain name.\n"
                        "2. Services Provided – Summarize the core services the company offers related to health data.\n"
                        "3. Data Types Handled – Specify the types of health-related data. Use the following data types:\n"
                        " Patient Summaries, E-Prescriptions, E-Dispensations, Medical Imaging Studies & Reports, Test & Diagnostic Results, Discharge Reports, Electronic Health Records(electronic version of a patient’s medical history, that is maintained by the provider over time), Health Determinants (data on factors impacting on health, including socioeconomic, environmental and behavioural determinants of health), \n"
                        " Healthcare Resource & Access Data(aggregated data on healthcare needs, resources allocated to healthcare, the provision of and access to healthcare, healthcare expenditure and financing ), Pathogen Data, Administrative & Claims Data, Genetic & Genomic Data, Molecular Data (Omics), Device-Generated Health Data \n"
                        " Wellness App Data, Health Workforce Data(data on professional status, and on the specialisation and institution of health professionals involved in the treatment of a natural person), Public Health Registry Data, Medical & Mortality Registry Data, Clinical Research Data, Other Medical Device Data, Product & Device Registry Data, Research Cohort, Questionnaire & Survey Data, Biobank Data  \n"
                        "4. Data Categories Handled - Omics (includes: Genetic & Genomic Data, Molecular Data (Omics), Biobank Data), Demographics(includes: Health Determinants, Health Workforce Data, Research Cohorts & Surveys), Clinical(includes: Patient Summaries, E-Prescriptions, E-Dispensations, Medical Imaging Studies & Reports, Test & Diagnostic Results, Discharge Reports, Electronic Health Records (EHRs), Medical & Mortality Registry Data, Clinical Research Data, Medical Device Data) \n" 
                        "Wellness (includes: Device-Generated Health Data, Wellness App Data); Administrative (includes: Administrative & Claims Data,Product & Device Registry Data, Healthcare Resource & Access Data, Health Workforce Data); Aggregate (Pathogen Data, Public Health Registry Data, Research Cohorts & Surveys (alternative placement here depending on data scope))  \n"
                        "5. Transparency Level – Assess how clearly the company discloses data practices (High/Medium/Low/Unknown).\n"
                        "6. Datasets Available – Indicate whether the company explicitly offers health-related datasets as a service, that could be used for research or product development by third parties (Yes/No/Unclear).\n"
                        "7. Dataset Description – Briefly summarize what kind of datasets are provided, if any.\n"
                        "8. Access Methods – How users or partners can access data (API/Portal/Request/Unknown/None).\n"
                        "9. Ease of Access – Evaluate how easy it is to actually obtain or interact with the data (Easy/Moderate/Difficult/Unknown).\n"
                        "10. Monetisation Model – Indicate if and how the company charges for accessing their datasets, if they actually provide data sets as a service(e.g., subscription, per-access fee, free, unclear, no dataset available).\n"
                        "11. Clients and Partners – Name any clients, collaborators, or partners mentioned in the content.\n"
                        "12. Contact Method – Identify the type of contact method offered (Email/Form/Phone/None). If available give multiple options.\n"
                        "13. Contact Here – Provide the actual contact email address or link to a contact form. If available give multiple options. \n"
                        "14. Website Check– Analyse whether the website in the database is the correct one. Indicate if the has domain changed, or if a website is outdated."
                    )
                }
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        # Parse the JSON response
        analysis = json.loads(response.choices[0].message.content)
        return analysis
    except Exception as e:
        print(f"OpenAI API error for {url}: {str(e)}")
        return None

def process_collection() -> List[Dict]:
    """Process all documents in the ChromaDB collection"""
    results = collection.get(include=["documents", "metadatas"])
    if not results or "documents" not in results:
        print("No documents found in ChromaDB.")
        return []

    # Group documents by URL
    url_to_documents = {}
    for doc, metadata in zip(results["documents"], results["metadatas"]):
        url = metadata.get("source_url", metadata.get("page_url", "Unknown URL"))
        url_to_documents.setdefault(url, []).append(doc)

    all_analyses = []
    
    for url, documents in url_to_documents.items():
        print(f"\nProcessing: {url}")
        combined_text = "\n\n".join(documents)
        
        # Analyze with OpenAI
        analysis = analyze_with_openai(combined_text, url)
        
        if analysis:
            analysis["url"] = url  # Add URL to the analysis
            all_analyses.append(analysis)
            print(f"Completed analysis for: {url}")
        else:
            print(f"Failed to analyze: {url}")

    return all_analyses

def save_results(analyses: List[Dict]):
    """Save results to CSV and JSON files"""
    if not analyses:
        print("No analyses to save.")
        return

    # Save to JSON
    with open(OUTPUT_JSON_FILE, 'w') as f:
        json.dump(analyses, f, indent=2)
    print(f"Saved detailed analysis to {OUTPUT_JSON_FILE}")

    # Save to CSV
    # csv_columns = [
    #     "Company Name", "Services Provided", "Data Types Handled",
    #     "Transparency Level", "Access Methods", "Legal Restrictions",
    #     "Storage Location", "Contact Method","Contact Here", "More Data Needed", "url"
    # ]
    
    # with open(OUTPUT_CSV_FILE, 'w', newline='', encoding='utf-8') as csvfile:
    #     writer = csv.DictWriter(csvfile, fieldnames=csv_columns)
    #     writer.writeheader()
        
    #     for analysis in analyses:
    #         row = {}
    #         url = analysis.get("url", "Unknown URL")
            
    #         # Handle different response formats
    #         if isinstance(analysis.get("data"), list):
    #             # Format where data is a list of objects
    #             data = analysis["data"][0] if analysis["data"] else {}
    #             for col in csv_columns:
    #                 if col != "url":
    #                     row[col] = data.get(col, "Unknown")
    #             row["url"] = url
                
    #         elif isinstance(analysis.get("data"), str):
    #             # Format where data is a CSV string
    #             csv_lines = analysis["data"].split('\n')
    #             if len(csv_lines) > 1:
    #                 headers = [h.strip() for h in csv_lines[0].split(',')]
    #                 values = [v.strip() for v in csv_lines[1].split(',')]
    #                 for header, value in zip(headers, values):
    #                     if header in csv_columns:
    #                         row[header] = value
    #                 row["url"] = url
            
    #         # Ensure all columns are present
    #         for col in csv_columns:
    #             if col not in row:
    #                 row[col] = "Unknown"
            
    #         writer.writerow(row)
    
    # print(f"Saved CSV report to {OUTPUT_CSV_FILE}")

if __name__ == "__main__":
    print("Starting health data accessibility analysis...")
    analyses = process_collection()
    
    if analyses:
        save_results(analyses)
        print("\nAnalysis complete!")
        print(f"CSV report: {OUTPUT_CSV_FILE}")
        print(f"Detailed JSON report: {OUTPUT_JSON_FILE}")
    else:

        print("No analyses were generated.")

