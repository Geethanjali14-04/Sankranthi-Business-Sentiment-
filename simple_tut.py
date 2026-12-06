
"""
Sankranti/Pongal 2027 Cultural & Business Sentiment Research
Main file: simple_tut.py

This version reuses research_evidence.json.
It does NOT repeat Tavily searches.

Required packages:
    langchain
    langchain-google-genai
    langchain-tavily
    python-dotenv

Run:
    python simple_tut.py
"""

import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

ANALYSIS_DATE = date.today().isoformat()
FESTIVAL = "Sankranti/Pongal 2027"
MODEL_NAME = "gemini-3.5-flash-lite"

OUTPUT_EVIDENCE = BASE_DIR / "research_evidence.json"
OUTPUT_RAW = BASE_DIR / "gemini_response.txt"
OUTPUT_FINAL = BASE_DIR / "final_output.json"

if not GOOGLE_API_KEY:
    raise EnvironmentError(
        "GOOGLE_API_KEY is missing. Check your .env file."
    )


# ============================================================
# 2. INITIALIZE GEMINI
# ============================================================

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=GOOGLE_API_KEY,
    max_retries=2,
    timeout=180,
)

print("Gemini initialized successfully.")
print("Analysis date:", ANALYSIS_DATE)


# ============================================================
# 3. PREPARE EXISTING TAVILY EVIDENCE
# ============================================================

def load_evidence() -> list[dict[str, Any]]:
    """Load the existing Tavily research evidence."""

    if not OUTPUT_EVIDENCE.exists():
        raise FileNotFoundError(
            "research_evidence.json was not found. "
            "Keep it in the same folder as simple_tut.py."
        )

    with OUTPUT_EVIDENCE.open("r", encoding="utf-8") as file:
        evidence = json.load(file)

    if not isinstance(evidence, list) or not evidence:
        raise ValueError(
            "research_evidence.json is empty or invalid."
        )

    for index, source in enumerate(evidence, start=1):
        if not isinstance(source, dict):
            raise ValueError(
                f"Invalid source record at position {index}."
            )

        if not source.get("source_id"):
            source["source_id"] = f"S{index}"

    print("Existing Tavily research loaded.")
    print("Total sources:", len(evidence))

    return evidence


def prepare_evidence(
    evidence: list[dict[str, Any]]
) -> str:
    """Prepare source information for Gemini."""

    prepared_sources = []

    for source in evidence:
        prepared_sources.append({
            "source_id": source.get("source_id"),
            "title": source.get("title"),
            "url": source.get("url"),
            "published_date": source.get("published_date"),
            "score": source.get("score"),
            "search_matches": source.get("search_matches", []),
            "content": (source.get("content") or "")[:2500],
        })

    return json.dumps(
        prepared_sources,
        indent=2,
        ensure_ascii=False
    )


# ============================================================
# 4. CREATE STRICT RESEARCH PROMPT
# ============================================================


def create_prompt(evidence_text: str) -> str:
    return f"""
You are a senior research analyst specializing in Indian festival
economics, regional culture, business intelligence, and evidence-based
market research.

PROJECT:
Cultural and Business Sentiment Analysis for Sankranti/Pongal 2027.

ANALYSIS DATE:
__ANALYSIS_DATE__

FESTIVAL:
__FESTIVAL__

TARGET STATES:
1. Andhra Pradesh
2. Telangana
3. Tamil Nadu
4. Kerala
5. Karnataka

YOUR TASK:
Analyze the supplied research evidence and produce a reliable,
source-based JSON report.

IMPORTANT:
Use ONLY the supplied evidence. Do not invent facts, URLs, statistics,
business regions, festival dates, market trends, or sentiment.

==================================================
1. SOURCE VERIFICATION RULES
==================================================

Assess every source individually using its source ID.

For each source:
- Identify what the source actually discusses.
- Identify its publisher and source type.
- Identify the relevant state, if supported.
- Determine whether it directly supports the claim.
- Classify its reliability as High, Medium, Low, or Not Relevant.
- Explain limitations.

Source classifications:
- Official government source
- Official tourism source
- Official agricultural/market source
- Established news organization
- Panchang/almanac
- Academic/research source
- Commercial website
- Blog
- Social media
- Other

IMPORTANT SOURCE RULES:

1. An official High Court calendar is a judicial calendar.
   Do not describe it as a state government public holiday
   notification.

2. A commercial calendar website is not an official government
   calendar.

3. A panchang can support traditional festival dates and timings.
   It does not establish an official government holiday.

4. Market-price aggregator websites are not automatically official
   APMC records.

5. General agricultural prices do not prove festival-specific
   business growth.

6. A transport announcement proves transport planning or service
   arrangements, not retail sales or positive business sentiment.

7. Cultural blogs can support general cultural context, but cannot
   prove sales, revenue, bookings, or economic growth.

8. A source about Kerala must not be used as evidence for Karnataka.
   A source about another state must not be assigned to a target
   state without a clear explanation.

9. Do not treat social media posts as verified official evidence
   unless the account and information are independently established.

10. Do not assign HIGH reliability merely because a publisher is
    well known. Evaluate the actual page and its relevance.

11. Identify duplicate URLs and repeated information.

12. Do not use irrelevant sources to support conclusions.

==================================================
2. FESTIVAL DATE ANALYSIS
==================================================

Analyze festival dates separately for each state.

Distinguish:
- Bhogi
- Makara Sankranti
- Pongal
- Kanuma
- Mattu Pongal
- Kaanum Pongal
- Other regional observances, where supported.

For Kerala, distinguish Makaravilakku and other temple observances
from the Sankranti/Pongal celebrations of other states.

For every date, provide:
- State
- Festival/event
- Date
- Evidence source IDs
- Verification status
- Explanation

Allowed verification statuses:
- Official Government Confirmation
- Supported by Panchang/Almanac
- Supported by Secondary Sources
- Requires Primary-Source Verification
- Insufficient Evidence

Never call a date officially government-confirmed unless an actual
government notification or official government calendar supports it.

Do not infer the date of Makaravilakku from an unrelated Kerala
tourism festival listing.

==================================================
3. BUSINESS REGION IDENTIFICATION
==================================================

Identify business regions only when the evidence supports them.

Potential sectors:
- Agriculture
- Agricultural markets
- Textiles
- Gold and jewellery
- Retail
- Food and sweets
- Transport
- Tourism
- Hospitality
- Small businesses

For each proposed region, provide:
- Region name
- State
- Relevant cities/districts
- Main business sectors
- Supporting source IDs
- What the sources actually establish
- Evidence classification
- Confidence
- Limitations

Use these evidence classifications:

A. Direct Festival-Specific Business Evidence
B. General Commercial Context
C. Cultural/Tourism Context
D. Transport/Operational Context
E. Insufficient Evidence

STRICT RULES:

- Do not invent business regions to achieve a minimum count.
- A city being famous for a festival does not prove business growth.
- A mandi price snapshot does not prove increased festival sales.
- A transport announcement does not prove retail growth.
- A cultural food article does not prove increased food sales.
- Do not claim hotel booking growth without booking or occupancy data.
- Do not claim increased customer demand without direct evidence.

It is acceptable to return zero verified business regions for a
state if the evidence is insufficient.

==================================================
4. STATE-WISE CULTURAL ANALYSIS
==================================================

Analyze all five states separately.

For each state include:
- Major festival traditions
- Important celebrations
- Traditional foods
- Agricultural connections
- Local cultural activities
- Relevant source IDs
- Evidence limitations

Clearly distinguish traditional background information from
specific evidence about 2027.

Do not invent regional customs or claim that a tradition is
universal across an entire state.

==================================================
5. BUSINESS SENTIMENT ANALYSIS
==================================================

Evaluate each state's festival-related commercial sentiment.

Allowed sentiment values:
- Positive
- Negative
- Neutral
- Mixed
- Insufficient Evidence

Confidence:
- High
- Medium
- Low

STRICT SENTIMENT RULES:

Positive sentiment requires direct evidence such as:
- Reported sales growth
- Verified demand increases
- Business surveys
- Market performance data
- Confirmed booking or occupancy growth
- Credible business-owner statements

Negative sentiment requires direct evidence such as:
- Reported sales decline
- Business disruption
- Verified losses
- Reduced demand
- Credible negative business surveys

Neutral sentiment requires actual evidence showing stable or
unchanged business conditions.

If the sources only discuss cultural traditions, festival dates,
transport arrangements, general market prices, or tourism
information, use:

"sentiment": "Insufficient Evidence"

Do not automatically classify a state as positive, negative, or
neutral.

For every sentiment conclusion provide:
- State
- Sentiment
- Confidence
- Supporting source IDs
- Evidence explanation
- Limitations

==================================================
6. HISTORICAL COMPARISON
==================================================

Use historical data only when the source supports the specific
comparison.

For every statistic:
- Mention the year.
- Mention the geographical coverage.
- Distinguish planned services from actual operations.
- Distinguish city-level data from statewide data.
- Preserve the original units.
- Cite source IDs.

Do not compare unrelated years or different geographical areas.

A single mandi price observation must be described as a snapshot,
not a trend.

Do not create historical statistics when evidence is missing.

==================================================
7. 2027 OUTLOOK
==================================================

Provide cautious, evidence-based observations for 2027.

For every outlook:
- State
- Sector
- Observation
- Supporting source IDs
- Confidence
- Explanation
- Limitations

Clearly label forecasts as projections, not confirmed outcomes.

Do not claim increased sales, revenue, bookings, or demand without
supporting evidence.

Use LOW confidence or Insufficient Evidence when the evidence is
weak.

==================================================
8. SOURCE QUALITY ASSESSMENT
==================================================

Assess every supplied source ID.

For each source include:
- source_id
- title
- publisher
- source_type
- relevant_state
- relevance
- reliability
- supported_claims
- limitations

Use:
- High: authoritative and directly relevant evidence.
- Medium: credible but indirect or limited evidence.
- Low: weak, promotional, outdated, or poorly supported evidence.
- Not Relevant: unrelated to the research question.

Do not omit sources simply because they are irrelevant.

Do not invent missing publisher names or article details.

==================================================
9. OVERALL FINDINGS
==================================================

Summarize:
- Strongest verified cultural findings
- Strongest verified business findings
- States with sufficient business evidence
- States with insufficient business evidence
- Most reliable source categories
- Major research limitations

Do not claim that a state has the strongest business opportunity
unless direct comparative evidence supports that conclusion.

If business evidence is insufficient across most states, state
that clearly.

Use an honest overall confidence level.

Overall sentiment must be "Insufficient Evidence" if the supplied
evidence does not support a reliable overall commercial sentiment.

==================================================
10. REQUIRED JSON OUTPUT
==================================================

Return ONLY valid JSON.

Do not return Markdown.
Do not use Markdown code fences.
Do not add explanatory text before or after the JSON.

Use this structure:

{{
  "analysis_date": "__ANALYSIS_DATE__",
  "festival": "__FESTIVAL__",
  "target_states": [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
  ],
  "festival_dates": [],
  "business_regions": [],
  "state_wise_analysis": [],
  "cultural_insights": [],
  "sentiment_summary": {{
    "overall_sentiment": "Insufficient Evidence",
    "overall_confidence": "Low",
    "state_wise_sentiment": []
  }},
  "historical_comparison": [],
  "2027_outlook": [],
  "source_quality_assessment": [],
  "limitations": [],
  "overall_findings": {{
    "summary": "",
    "strongest_verified_findings": [],
    "insufficient_evidence_areas": [],
    "overall_confidence": "Low"
  }}
}}

==================================================
11. FINAL VALIDATION
==================================================

Before returning JSON, verify:

1. All five target states are included.
2. All supplied source IDs are assessed exactly once in the
   source-quality assessment.
3. No source ID is invented.
4. Every factual claim has supporting source IDs.
5. Irrelevant sources are not used to support claims.
6. No unsupported business regions are included.
7. No unsupported sales or revenue claims are included.
8. No unsupported festival dates are called officially confirmed.
9. Historical statistics include their correct year and geography.
10. Missing evidence is explicitly acknowledged.
11. All JSON keys and values are valid.
12. No extra text appears outside the JSON.

If evidence is insufficient, report insufficient evidence instead
of guessing.

==================================================
RESEARCH EVIDENCE
==================================================

{evidence_text}
"""



# ============================================================
# 5. CLEAN GEMINI JSON RESPONSE
# ============================================================


def extract_json_text(raw_text: str) -> str:
    """Extract and validate JSON returned by Gemini."""

    text = raw_text.strip()

    # Remove Markdown code fences.
    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s*```$", "", text)

    # Find the JSON object.
    start = text.find("{")

    if start == -1:
        raise ValueError("No JSON object found in Gemini response.")

    # Extract a complete JSON object while respecting quoted strings.
    depth = 0
    in_string = False
    escaped = False
    end = -1

    for i in range(start, len(text)):
        char = text[i]

        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1

                if depth == 0:
                    end = i
                    break

    if end == -1:
        raise ValueError("Gemini returned incomplete JSON.")

    json_text = text[start:end + 1]

    # Validate JSON without silently changing research content.
    try:
        json.loads(json_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON returned by Gemini: {error}. "
            "Check gemini_response.txt for the original response."
        ) from error

    return json_text



# ============================================================
# 6. VALIDATE FINAL OUTPUT
# ============================================================

def validate_output(
    data: dict[str, Any],
    evidence: list[dict[str, Any]]
) -> None:
    """Validate JSON structure, five states and source references."""

    required_keys = [
        "analysis_date",
        "festival",
        "target_states",
        "festival_dates",
        "business_regions",
        "state_wise_analysis",
        "cultural_insights",
        "sentiment_summary",
        "historical_comparison",
        "2027_outlook",
        "source_quality_assessment",
        "limitations",
        "overall_findings",
    ]

    missing = [key for key in required_keys if key not in data]

    if missing:
        raise ValueError(f"Missing required JSON keys: {missing}")

    expected_states = {
        "Andhra Pradesh",
        "Telangana",
        "Tamil Nadu",
        "Kerala",
        "Karnataka",
    }

    # Validate target states.
    if not isinstance(data["target_states"], list):
        raise ValueError("target_states must be a JSON array.")

    if not expected_states.issubset(set(data["target_states"])):
        raise ValueError("One or more target states are missing.")

    # Validate state-wise analysis.
    state_entries = data["state_wise_analysis"]

    if not isinstance(state_entries, list):
        raise ValueError("state_wise_analysis must be a JSON array.")

    returned_states = {
        item.get("state")
        for item in state_entries
        if isinstance(item, dict)
    }

    missing_states = expected_states - returned_states

    if missing_states:
        raise ValueError(f"Missing states: {sorted(missing_states)}")

    # Validate sentiment summary as an OBJECT.
    sentiment = data["sentiment_summary"]

    if not isinstance(sentiment, dict):
        raise ValueError("sentiment_summary must be a JSON object.")

    sentiment_required = [
        "overall_sentiment",
        "overall_confidence",
        "state_wise_sentiment",
    ]

    missing_sentiment = [
        key for key in sentiment_required if key not in sentiment
    ]

    if missing_sentiment:
        raise ValueError(
            f"Missing sentiment_summary fields: {missing_sentiment}"
        )

    if not isinstance(sentiment["state_wise_sentiment"], list):
        raise ValueError(
            "sentiment_summary.state_wise_sentiment must be a JSON array."
        )

    # Validate overall findings.
    findings = data["overall_findings"]

    if not isinstance(findings, dict):
        raise ValueError("overall_findings must be a JSON object.")

    # Validate array sections.
    array_sections = [
        "festival_dates",
        "business_regions",
        "state_wise_analysis",
        "cultural_insights",
        "historical_comparison",
        "2027_outlook",
        "source_quality_assessment",
        "limitations",
    ]

    for section_name in array_sections:
        if not isinstance(data[section_name], list):
            raise ValueError(
                f"{section_name} must be a JSON array."
            )

    # Get valid source IDs from existing research.
    valid_source_ids = {
        str(item.get("source_id"))
        for item in evidence
        if item.get("source_id")
    }

    # Check source references in report sections.
    sections_to_check = [
        "festival_dates",
        "business_regions",
        "state_wise_analysis",
        "cultural_insights",
        "historical_comparison",
        "2027_outlook",
        "sentiment_summary",
    ]

    invalid_ids = set()

    def check_source_references(obj: Any) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():

                if key in (
    "source_ids",
    "relevant_source_ids",
    "evidence_source_ids",
    "supporting_source_ids",):
                    if not isinstance(value, list):
                        raise ValueError(
                            f"{key} must be a JSON array."
                        )

                    for source_id in value:
                        if str(source_id) not in valid_source_ids:
                            invalid_ids.add(str(source_id))

                else:
                    check_source_references(value)

        elif isinstance(obj, list):
            for item in obj:
                check_source_references(item)

    for section_name in sections_to_check:
        check_source_references(data[section_name])

    if invalid_ids:
        raise ValueError(
            "Invalid source IDs found: "
            + ", ".join(sorted(invalid_ids))
        )

    # Validate source audit.
    source_audit = data["source_quality_assessment"]

    audited_ids = [
        str(item.get("source_id"))
        for item in source_audit
        if isinstance(item, dict) and item.get("source_id")
    ]

    if len(audited_ids) != len(set(audited_ids)):
        raise ValueError("Duplicate source IDs in source assessment.")

    audited_id_set = set(audited_ids)

    missing_audit_ids = valid_source_ids - audited_id_set
    extra_audit_ids = audited_id_set - valid_source_ids

    if missing_audit_ids:
        raise ValueError(
            "Sources not assessed: "
            + ", ".join(sorted(missing_audit_ids))
        )

    if extra_audit_ids:
        raise ValueError(
            "Unknown sources in source assessment: "
            + ", ".join(sorted(extra_audit_ids))
        )

    print("JSON structure validated.")
    print("All five states are present.")
    print("Sentiment summary validated.")
    print("Source IDs checked.")
    print("All research sources assessed.")



# ============================================================
# 7. RUN GEMINI ANALYSIS
# ============================================================


def run_gemini_analysis(
    evidence_text: str,
    evidence: list[dict[str, Any]]
) -> dict[str, Any]:

    print("\nPreparing Gemini prompt...")

    prompt = create_prompt(evidence_text)

    print("Sending existing evidence to Gemini...")
    print("Please wait. This may take a few minutes.")

    response = llm.invoke(prompt)

    response_content = response.content

    if isinstance(response_content, str):
        raw_text = response_content

    elif isinstance(response_content, list):
        text_parts = []

        for part in response_content:
            if isinstance(part, dict):
                text_parts.append(str(part.get("text", "")))
            else:
                text_parts.append(str(part))

        raw_text = "\n".join(text_parts)

    else:
        raw_text = str(response_content)

    # Save original Gemini response.
    with OUTPUT_RAW.open("w", encoding="utf-8") as file:
        file.write(raw_text)

    print("Raw response saved:", OUTPUT_RAW)

    # Extract and validate JSON.
    try:
        json_text = extract_json_text(raw_text)
        final_data = json.loads(json_text)

    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"Gemini returned invalid JSON: {exc}\n"
            f"Original response is available at: {OUTPUT_RAW}\n"
            "Please inspect the reported line before retrying."
        ) from exc

    if not isinstance(final_data, dict):
        raise ValueError(
            "Gemini output must be a JSON object."
        )

    # Validate research structure and source IDs.
    validate_output(final_data, evidence)

    # Save final JSON only after successful validation.
    with OUTPUT_FINAL.open("w", encoding="utf-8") as file:
        json.dump(
            final_data,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nJSON structure validated.")
    print("Source IDs checked.")
    print("Final JSON saved:", OUTPUT_FINAL)

    return final_data


# ============================================================
# 8. MAIN PROGRAM
# ============================================================

def main() -> None:

    print("\n" + "=" * 65)
    print("SANKRANTI/PONGAL 2027 RESEARCH AUTOMATION")
    print("=" * 65)

    try:

        # Load existing 75 Tavily sources.
        all_sources = load_evidence()

        # Prepare evidence for Gemini.
        evidence_text = prepare_evidence(all_sources)

        print("\nResearch evidence prepared.")
        print("Tavily searches will NOT be repeated.")

        # Run Gemini analysis.
        final_data = run_gemini_analysis(
            evidence_text=evidence_text,
            evidence=all_sources
        )

        print("\n" + "=" * 65)
        print("RESEARCH ANALYSIS COMPLETED SUCCESSFULLY")
        print("=" * 65)

        print(
            "Sources reused:",
            len(all_sources)
        )

        print(
            "Business regions returned:",
            len(final_data.get("business_regions", []))
        )

        print(
            "States analyzed:",
            len(final_data.get("state_wise_analysis", []))
        )

        print(
            "Sources assessed:",
            len(final_data.get("source_quality_assessment", []))
        )

        print("\nGenerated files:")

        print("1.", OUTPUT_EVIDENCE)
        print("2.", OUTPUT_RAW)
        print("3.", OUTPUT_FINAL)

    except KeyboardInterrupt:

        print("\nProgram stopped by user.")
        sys.exit(1)

    except Exception as exc:

        print("\nPROGRAM FAILED")
        print("Error:", exc)

        print(
            "\nCheck your API key, evidence file, internet connection "
            "and error message."
        )

        sys.exit(1)


if __name__ == "__main__":
    main()
