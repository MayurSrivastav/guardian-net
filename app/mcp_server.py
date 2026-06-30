import sys
import uuid
import datetime
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("GuardianNet-MCP-Server")

# Simulated databases
TOXICITY_BLOCKLIST = ["hack", "destroy", "steal", "kill", "die", "bomb", "stupid", "idiot", "hate"]

PEDAGOGICAL_GUIDELINES = {
    "elementary": "Keep language simple (3rd-grade level). Avoid heavy jargon, scary or violent topics. Focus on clarity and friendly tone.",
    "middle": "Keep language at 6th-grade level. Define complex words. Keep themes appropriate for adolescents, no references to substance abuse or explicit violence.",
    "high": "Keep language at 9th to 12th-grade level. Technical terms allowed if relevant. Moderate complexity is okay, but maintain academic/safety filters.",
    "general": "Standard educational tone. Accessible language, clear structure."
}

@mcp.tool()
def check_toxicity_database(text: str) -> str:
    """Checks the local safety database for toxic terms or slurs.

    Args:
        text: The text string to scan.

    Returns:
        A report summarizing matched terms and risk severity.
    """
    lower_text = text.lower()
    matches = [word for word in TOXICITY_BLOCKLIST if word in lower_text]
    
    if matches:
        return f"Toxicity scan: FLAGGED. Matched forbidden terms: {', '.join(matches)}. Severity: HIGH."
    return "Toxicity scan: SAFE. No matching terms found in blocklist."


@mcp.tool()
def fetch_pedagogical_guidelines(grade_level: str) -> str:
    """Retrieves guidelines and complexity restrictions for a target student audience.

    Args:
        grade_level: One of 'elementary', 'middle', 'high', or 'general'.

    Returns:
        Rules and restrictions for the target audience.
    """
    level = grade_level.lower().strip()
    return PEDAGOGICAL_GUIDELINES.get(level, PEDAGOGICAL_GUIDELINES["general"])


@mcp.tool()
def log_security_event(event_type: str, details: str, severity: str) -> str:
    """Logs a security threat or policy violation to the security event log.

    Args:
        event_type: Type of threat (e.g. 'injection', 'data_leak').
        details: Specific text or behavior flagged.
        severity: Severity level ('INFO', 'WARNING', 'CRITICAL').

    Returns:
        Log confirmation with an event ID.
    """
    event_id = str(uuid.uuid4())[:8]
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    # Log to stderr so we don't interfere with stdio JSON-RPC transport
    print(f"[SECURITY EVENT LOG] {timestamp} | ID: {event_id} | Type: {event_type} | Severity: {severity} | Details: {details}", file=sys.stderr)
    return f"Incident logged successfully. Event ID: GNET-{event_id}."


@mcp.tool()
def get_accessibility_suggestions(text: str) -> str:
    """Analyzes text complexity and readability for accessibility.

    Args:
        text: The text to analyze.

    Returns:
        Suggestions for improving readability and accessibility.
    """
    words = text.split()
    sentences = text.count('.') + text.count('!') + text.count('?')
    if sentences == 0:
        sentences = 1
    
    avg_sentence_length = len(words) / sentences
    suggestions = []
    
    if avg_sentence_length > 15:
        suggestions.append("Sentences are long (average > 15 words). Consider breaking them into shorter, simpler statements.")
    if len(text) > 200 and sentences == 1:
        suggestions.append("Dense text block detected without punctuation. Add periods or lists for visual clarity.")
        
    if not suggestions:
        return "Accessibility audit: EXCELLENT. Readable and structurally sound."
    
    return f"Accessibility suggestions:\n" + "\n".join(f"- {s}" for s in suggestions)


if __name__ == "__main__":
    # Start STDIO server
    mcp.run(transport="stdio")
