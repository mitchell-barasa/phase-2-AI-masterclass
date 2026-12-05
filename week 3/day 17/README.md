# Kiambu Poultry Farm — Egg Production REST API

A lightweight Flask REST API built to help a poultry farmer in Kiambu track daily egg production across three sheds (`Shed A`, `Shed B`, `Shed C`) and pull running totals without manually summing WhatsApp messages every Saturday.

## Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/eggs` | Log a daily egg collection record (`shed`, `date`, `count`) |
| `GET` | `/api/eggs` | Retrieve all logged records with running totals and per-shed summaries |

### Example `POST /api/eggs` Payload
```json
{
  "shed": "Shed A",
  "date": "2026-12-05",
  "count": 145
}