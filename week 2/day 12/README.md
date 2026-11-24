# Nairobi Property Inquiry Extractor

A Python script that automates lead data extraction for a Nairobi real estate agent. It takes raw WhatsApp inquiry messages and uses the Gemini API with structured JSON outputs to extract key property details into a clean Python dictionary.

## Extracted Fields & Why They Matter

- **`property_type`**: Identifies the kind of unit (e.g., house, apartment, bedsitter) so the agent can immediately filter their available inventory.
- **`bedrooms`**: Specifies the size needed, preventing the agent from pitching 1-bedroom units to families looking for 3-bedroom homes.
- **`location`**: Pinpoints the target Nairobi neighborhood (e.g., Kileleshwa, Westlands, Kilimani) to match listings in the right area.
- **`budget_kes`**: Converts informal shorthand (like `80k` or `20k`) into a standardized integer in Kenyan Shillings for quick spreadsheet sorting and affordability checks.
- **`rental_or_sale`**: Separates monthly rental leads from property buyers, which require completely different follow-up workflows and commission structures.
-