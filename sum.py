import re
import PyPDF2
import pytesseract
from PIL import Image # Pillow is needed for pytesseract functionality

# IMPORTANT: Set the path to the Tesseract executable if it's not in your system PATH.
# Uncomment and modify the line below if you encounter a TesseractNotFoundError.
# For Windows, it might look like:
# pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# For macOS (if installed via Homebrew, it's usually in PATH, e.g., /opt/homebrew/bin/tesseract)
# For Linux (if installed via package manager, it's usually in PATH, e.g., /usr/bin/tesseract)

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text from a PDF file, first trying PyPDF2 and then falling back to OCR if no text is found.

    Args:
        pdf_path: The file path to the PDF document.

    Returns:
        A single string containing all the text extracted from the PDF,
        or an empty string if an error occurs.
    """
    text = ""
    extracted_via_pypdf2 = False

    try:
        # --- Attempt 1: Extract text using PyPDF2 (for selectable text PDFs) ---
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            if not reader.pages:
                print(f"Warning: PDF file '{pdf_path}' has no pages or is empty.")
                return ""

            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                page_text = page.extract_text()
                if page_text and page_text.strip(): # Check if extracted text is not just whitespace
                    text += page_text
                    extracted_via_pypdf2 = True

    except FileNotFoundError:
        print(f"Error: The PDF file was not found at '{pdf_path}'. Please check the path.")
        return ""
    except PyPDF2.errors.PdfReadError:
        print(f"Error: Could not read PDF file '{pdf_path}'. It might be corrupted or encrypted.")
        # Continue to OCR attempt if PyPDF2 failed due to corruption/encryption (OCR might still work on images)
        pass
    except Exception as e:
        print(f"An unexpected error occurred with PyPDF2 for '{pdf_path}': {e}")
        # Continue to OCR attempt if PyPDF2 failed for other reasons
        pass

    if not extracted_via_pypdf2:
        print(f"Warning: No selectable text found in PDF '{pdf_path}' using PyPDF2. "
              "Attempting Optical Character Recognition (OCR) with Tesseract...")
        try:
            # --- Attempt 2: Extract text using Tesseract OCR (for scanned/image-based PDFs) ---
            # pytesseract.image_to_string can take a PDF path directly.
            # This relies on the Tesseract OCR engine (and potentially Ghostscript/Poppler) being installed.
            ocr_text = pytesseract.image_to_string(pdf_path)
            if ocr_text and ocr_text.strip(): # Check if OCR actually returned text
                text = ocr_text
                print(f"OCR successful for '{pdf_path}'.")
            else:
                print(f"Warning: OCR also failed to extract text from '{pdf_path}'. "
                      "This could be due to very poor image quality in the PDF, "
                      "an unusual PDF structure, or Tesseract/its dependencies (like Ghostscript/Poppler) "
                      "not being correctly installed/configured.")

        except pytesseract.TesseractNotFoundError:
            print("\n" + "="*70)
            print("ERROR: Tesseract OCR engine not found.")
            print("Please install Tesseract and ensure its executable is in your system PATH,")
            print("or specify its path using 'pytesseract.tesseract_cmd'.")
            print("Refer to installation instructions for Tesseract OCR (e.g., GitHub Wiki for Windows).")
            print("="*70 + "\n")
        except Exception as e:
            print(f"An unexpected error occurred during OCR for '{pdf_path}': {e}")

    if not text.strip(): # Final check if text is still empty or only whitespace
        print(f"Final Status: No meaningful text extracted from '{pdf_path}' by either method.")
        return ""

    return text

def summarize_legal_document(document_text: str, file_name: str = "Unknown File") -> dict:
    """
    Summarizes a legal document by extracting key information and identifying risks.

    Args:
        document_text: The full text content of the legal document.
        file_name: The name of the document file (optional, for context).

    Returns:
        A dictionary containing the summarized information.
    """

    # Legal-specific settings
    # These keywords help identify potential risk clauses in the document.
    RISK_KEYWORDS = [
        "unlimited liability", "personal guarantee", "non-compete",
        "confidentiality breach", "penalty", "termination",
        "indemnification", "force majeure", "breach of contract",
        "liquidated damages", "arbitration", "governing law"
    ]

    summary = {
        "file_info": {
            "name": file_name,
            "type": "Unidentified",
        },
        "date_of_document": "Not Found",
        "parties": "Not Found",
        "identified_risks": [],
        "risk_assessment": {
            "summary": "No specific risks identified based on keywords.",
            "recommendation": "Always seek legal counsel for a thorough review."
        }
    }

    # If document_text is empty or just whitespace, skip summarization
    if not document_text or not document_text.strip():
        summary["risk_assessment"]["summary"] = "No document text provided for summarization."
        summary["risk_assessment"]["recommendation"] = "Please ensure the PDF can be read or provide text content."
        return summary

    # --- 1. Identify Document Type ---
    # Simple keyword matching to infer the document type.
    document_text_lower = document_text.lower()
    if re.search(r"\b(employment|job agreement|service contract)\b", document_text_lower):
        summary["file_info"]["type"] = "Employment Agreement"
    elif re.search(r"\b(rent agreement|lease agreement|tenancy agreement)\b", document_text_lower):
        summary["file_info"]["type"] = "Rent/Lease Agreement"
    elif re.search(r"\b(purchase agreement|sale deed|bill of sale|acquisition agreement)\b", document_text_lower):
        summary["file_info"]["type"] = "Purchase/Sale Agreement"
    elif re.search(r"\b(non-disclosure agreement|nda)\b", document_text_lower):
        summary["file_info"]["type"] = "Non-Disclosure Agreement (NDA)"
    elif re.search(r"\b(partnership agreement)\b", document_text_lower):
        summary["file_info"]["type"] = "Partnership Agreement"
    elif re.search(r"\b(loan agreement|promissory note)\b", document_text_lower):
        summary["file_info"]["type"] = "Loan Agreement"
    elif re.search(r"\b(terms and conditions|terms of service)\b", document_text_lower):
        summary["file_info"]["type"] = "Terms and Conditions"
    elif re.search(r"\b(will and testament|last will)\b", document_text_lower):
        summary["file_info"]["type"] = "Will and Testament"
    elif re.search(r"\b(affidavit|declaration)\b", document_text_lower):
        summary["file_info"]["type"] = "Affidavit/Declaration"
    elif re.search(r"\b(power of attorney)\b", document_text_lower):
        summary["file_info"]["type"] = "Power of Attorney"
    elif re.search(r"\b(memorandum of understanding|mou)\b", document_text_lower):
        summary["file_info"]["type"] = "Memorandum of Understanding (MOU)"
    else:
        # Fallback for general agreements or contracts
        if re.search(r"\b(agreement|contract)\b", document_text_lower):
            summary["file_info"]["type"] = "General Agreement/Contract"


    # --- 2. Extract Date of Document Creation ---
    # Common date patterns (DD/MM/YYYY, MM/DD/YYYY, YYYY-MM-DD, Month Day, Year)
    date_patterns = [
        r"\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b",  # DD/MM/YYYY or MM/DD/YYYY
        r"\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2})\b",  # YYYY-MM-DD
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
        r"\b(?:\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4})\b"
    ]
    for pattern in date_patterns:
        match = re.search(pattern, document_text)
        if match:
            summary["date_of_document"] = match.group(0)
            break

    # --- 3. Extract Parties Involved ---
    # This is a challenging task without Named Entity Recognition (NER).
    # We'll use simple regex to find names around common legal phrases.
    # This pattern looks for "between [Party A] and [Party B]" or "by and between [Party A] and [Party B]"
    # It assumes parties are often introduced with specific phrasing.
    parties_match = re.search(
        r"(?:between|by and between)\s+([^,;]+?)\s+(?:and)\s+([^,;]+?)(?:\s+hereinafter|$)",
        document_text, re.IGNORECASE
    )
    if parties_match:
        party_a = parties_match.group(1).strip()
        party_b = parties_match.group(2).strip()
        summary["parties"] = f"From: {party_a.replace(' and', '')}, To: {party_b.replace(' and', '')}"
    else:
        # Alternative pattern for "Made and entered into by"
        parties_match_alt = re.search(
            r"(?:Made and entered into by|This Agreement is made by|This Deed is made by)\s+([^,;]+?)\s+(?:and)\s+([^,;]+?)(?:\s+hereinafter|$)",
            document_text, re.IGNORECASE
        )
        if parties_match_alt:
            party_a = parties_match_alt.group(1).strip()
            party_b = parties_match_alt.group(2).strip()
            summary["parties"] = f"From: {party_a.replace(' and', '')}, To: {party_b.replace(' and', '')}"


    # --- 4. Identify Risks and Provide Recommendations ---
    found_risks = []
    for keyword in RISK_KEYWORDS:
        if keyword.lower() in document_text_lower:
            # Find context around the keyword
            context_match = re.search(
                f".{{0,100}}{re.escape(keyword)}.{'{0,100}'}",
                document_text, re.IGNORECASE | re.DOTALL
            )
            if context_match:
                found_risks.append({
                    "keyword": keyword,
                    "context": context_match.group(0).strip().replace('\n', ' ')
                })
            else:
                found_risks.append({"keyword": keyword, "context": "Context not fully captured."})

    if found_risks:
        summary["identified_risks"] = found_risks
        summary["risk_assessment"]["summary"] = "Potentially risky clauses identified. Details below."
        summary["risk_assessment"]["recommendation"] = (
            "**Recommendation:** These keywords indicate clauses that may have significant implications. "
            "You **should** thoroughly review these sections with legal counsel. "
            "You **should not** sign or agree to the document without fully understanding the impact "
            "of these clauses on your rights and obligations."
        )
    else:
        summary["risk_assessment"]["summary"] = "No obvious high-risk keywords detected, but this is not a guarantee of safety."
        summary["risk_assessment"]["recommendation"] = (
            "**Recommendation:** While no major risk keywords were flagged, this summarizer is not a substitute for legal advice. "
            "You **should** always have a qualified legal professional review any important document "
            "before signing or making commitments. "
            "You **should not** assume the document is risk-free based solely on this automated summary."
        )

    return summary

# --- Example Usage ---
if __name__ == "__main__":
    # Example for text document (as before)
    sample_legal_document_text = """
    This Employment Agreement ("Agreement") is made and entered into as of this 15th day of August, 2025,
    by and between Alpha Corp, having its principal place of business at 123 Business Lane ("Employer"),
    and Jane Doe, residing at 456 Main Street ("Employee").

    WHEREAS, Employer desires to employ Employee and Employee desires to be employed by Employer
    upon the terms and conditions hereinafter set forth;

    NOW, THEREFORE, in consideration of the mutual covenants and agreements contained herein,
    the parties agree as follows:

    1. Term of Employment. The term of employment shall commence on August 15, 2025,
       and shall continue until terminated in accordance with the provisions of this Agreement.

    2. Compensation. Employee shall receive an annual salary of $100,000.

    3. Confidentiality. Employee agrees to keep all proprietary information confidential.
       A breach of confidentiality will result in immediate termination and potential legal action.

    4. Non-Compete. For a period of two (2) years following the termination of employment,
       Employee shall not engage in any business competitive with Employer within a 50-mile radius.
       This clause imposes significant liquidated damages for any violation.

    5. Termination. Either party may terminate this Agreement with thirty (30) days' prior written notice.
       Employer reserves the right of immediate termination for cause.

    6. Governing Law. This Agreement shall be governed by and construed in accordance with the laws
       of the State of California, without regard to its conflict of laws principles.

    7. Indemnification. Employee agrees to indemnify and hold harmless Employer from any claims.

    IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.
    """

    print("--- Legal Document Summary (from raw text) ---")
    summary_result_text = summarize_legal_document(sample_legal_document_text, "Employment Contract_JaneDoe.txt")
    print(f"File Name: {summary_result_text['file_info']['name']}")
    print(f"Document Type: {summary_result_text['file_info']['type']}")
    print(f"Date of Document: {summary_result_text['date_of_document']}")
    print(f"Parties: {summary_result_text['parties']}")
    print("\n--- Identified Risks ---")
    if summary_result_text['identified_risks']:
        for i, risk in enumerate(summary_result_text['identified_risks']):
            print(f"  {i+1}. Keyword: '{risk['keyword']}'")
            print(f"     Context: \"{risk['context']}...\"")
    else:
        print("  None found based on keywords.")
    print("\n--- Risk Assessment ---")
    print(f"Summary: {summary_result_text['risk_assessment']['summary']}")
    print(f"Recommendation: {summary_result_text['risk_assessment']['recommendation']}")
    print("\n" + "="*50 + "\n")


    # --- Example Usage for PDF Document ---
    # IMPORTANT: Replace 'path/to/your/document.pdf' with the actual path to your PDF file.
    # For this example to run, you would need to have a PDF file at the specified path.
    # Using a raw string (r"...") is recommended for Windows paths to avoid issues with backslashes.
    pdf_file_path = r"D:\Code\Project\Law-documents\Agreement.pdf" # Corrected path format
    # To test, you might create a dummy PDF with content similar to sample_legal_document_text
    # and save it as legal_document.pdf in the same directory as this script.

    print(f"--- Legal Document Summary (from PDF: {pdf_file_path}) ---")
    pdf_document_text = extract_text_from_pdf(pdf_file_path)

    if pdf_document_text:
        summary_result_pdf = summarize_legal_document(pdf_document_text, pdf_file_path)
        print(f"File Name: {summary_result_pdf['file_info']['name']}")
        print(f"Document Type: {summary_result_pdf['file_info']['type']}")
        print(f"Date of Document: {summary_result_pdf['date_of_document']}")
        print(f"Parties: {summary_result_pdf['parties']}")
        print("\n--- Identified Risks ---")
        if summary_result_pdf['identified_risks']:
            for i, risk in enumerate(summary_result_pdf['identified_risks']):
                print(f"  {i+1}. Keyword: '{risk['keyword']}'")
                print(f"     Context: \"{risk['context']}...\"")
        else:
            print("  None found based on keywords.")
        print("\n--- Risk Assessment ---")
        print(f"Summary: {summary_result_pdf['risk_assessment']['summary']}")
        print(f"Recommendation: {summary_result_pdf['risk_assessment']['recommendation']}")
    else:
        print("Could not extract text from PDF. Summary not generated.")
