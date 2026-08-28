# 📦 3D E-Commerce Box Recommendation Engine

An intelligent, multi-tier packaging optimization engine built with **Django 5.2** and **Django REST Framework 3.18**. It automates shipping box selection for e-commerce orders to minimize shipping costs, eliminate cardboard waste, and prevent packaging errors.

---

## 🚀 Key Features

* **🖥️ Interactive Graphical Web Dashboard**: Visual UI at root (`/`) with real-time KPI metrics, customer order selector, 3D box dimension spec cards, and animated algorithmic calculation traces.
* **Tier 1 (Volumetric & Weight SQL Pre-Filter)**: Rapidly filters candidate boxes at the database level based on total order weight and volume (multiplied by a configurable `safety_factor`), sorted cheapest first.
* **Tier 2 (3D Geometric Rotation Verification)**: Evaluates all $3! = 6$ spatial rotation permutations for every item in an order to guarantee physical geometric fit within candidate box dimensions, applying `fit_tolerance_cm`.
* **Manual Pack Fallback**: Automatically flags oversized or overweight items that exceed all standard boxes with `confidence: "none"` and routes them to warehouse manual packing stations.
* **Warehouse Packer Overrides**: Captures operational feedback when warehouse packers select alternative boxes (with logged reasons) for safety factor tuning and future ML ranker models.
* **Configurable Singleton Engine**: Tune safety margins and tolerances dynamically via API/Admin without deploying code.
* **Complete Test Coverage**: 19 automated unit and integration tests verifying filtering, 3D geometry, recommender orchestration, and API endpoints.

---

## ⚙️ Final Project Parameters & Configuration

| Parameter | Default Value | Location | Description |
|---|---|---|---|
| **`safety_factor`** | `1.35` | `PackingConfig.safety_factor` | Multiplier applied to total order volume in Tier 1 to account for dunnage, padding, and non-cuboid stacking. |
| **`fit_tolerance_cm`** | `0.00` cm | `PackingConfig.fit_tolerance_cm` | Tolerance margin (in cm) added to box dimensions during Tier 2 rotation checks to absorb measurement noise. |
| **`algorithm_version`** | `tier1_tier2_v1` | `BoxRecommendationService` | Version identifier attached to generated recommendation records. |
| **`confidence`** | `high`, `estimated`, `none` | `BoxRecommendation.confidence` | Verification level (`high`: geometrically verified, `none`: no standard box fits / manual pack). |
| **`permutations`** | 6 unique 3D axes | `packing/services/fit_check.py` | $(L, W, H), (L, H, W), (W, L, H), (W, H, L), (H, L, W), (H, W, L)$. |

---

## 📐 Data Models

```
┌──────────────┐          ┌──────────────┐          ┌───────────────────────┐
│   Product    │          │    Order     │ 1      1 │   BoxRecommendation   │
├──────────────┤          ├──────────────┼──────────┼───────────────────────┤
│ sku (indexed)│          │ created_at   │          │ algorithm_version     │
│ length_cm    │          │ total_volume │          │ confidence (enum)     │
│ width_cm     │          │ total_weight │          │ total_cost            │
│ height_cm    │          └──────┬───────┘          │ requires_manual_pack  │
│ weight_kg    │                 │ 1                └───────────┬───────────┘
│ is_fragile   │                 │                              │ 1
│ is_stackable │                 ▼ N                            ▼ N
└──────┬───────┘          ┌──────────────┐          ┌───────────────────────┐
       │ 1                │  OrderItem   │          │ RecommendationBoxLine │
       └─────────────────►├──────────────┤          ├───────────────────────┤
                        N │ quantity     │          │ box (FK Box)          │
                          └──────────────┘          │ packed_items (JSON)   │
                                                    └───────────┬───────────┘
                                                                │ N
                                                                ▼ 1
┌───────────────────────────┐                       ┌───────────────────────┐
│       PackingConfig       │                       │          Box          │
├───────────────────────────┤                       ├───────────────────────┤
│ name, is_active           │                       │ name (unique)         │
│ safety_factor (1.35)      │                       │ internal_length_cm    │
│ fit_tolerance_cm (0.00)   │                       │ internal_width_cm     │
│ get_active() fallback     │                       │ internal_height_cm    │
└───────────────────────────┘                       │ max_weight_kg (idx)   │
                                                    │ cost (ordering idx)   │
                                                    │ is_active (idx)       │
                                                    └───────────────────────┘
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Git & PowerShell / Terminal

### 2. Setup Virtual Environment & Install Dependencies

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux / Git Bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run Database Migrations

```powershell
python manage.py migrate
```

---

## 📦 Seed Data Management Commands

Populate the database with realistic boxes, catalog products, sample customer orders, and extreme edge cases:

```powershell
# 1. Seed 10 standard boxes & default packing config (safety_factor=1.35)
python manage.py seed_boxes

# 2. Seed 10 realistic product SKUs (books, laptops, mugs, apparel, monitors, etc.)
python manage.py seed_products

# 3. Seed 8 sample single-item and multi-item customer orders
python manage.py seed_orders

# 4. Seed 5 edge cases (150cm surfboard, 50kg anvil, tight-fit mailer, rotated fit, bulk order)
python manage.py seed_edge_cases
```

---

## 🧪 Running Automated Tests

Run the complete 19-test suite covering Tier 1 volumetric queries, Tier 2 rotation permutations, recommender orchestration, manual pack fallbacks, and REST API endpoints:

```powershell
python manage.py test packing
```

---

## 🌐 Running the Application

```powershell
python manage.py runserver
```

* **🖥️ Interactive Web Dashboard**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/) *(visual UI for selecting orders & viewing 3D recommendations)*
* **⚡ Interactive DRF API**: [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)
* **🛡️ Django Admin Portal**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
  *(Create admin credentials with `python manage.py createsuperuser`)*

---

## 🔌 API Reference & Endpoints

| Method | Endpoint | Description | Search & Filter Parameters |
|---|---|---|---|
| `GET`, `POST` | `/api/products/` | List and create catalog products | `?search=SKU`, `?is_fragile=true`, `?is_stackable=true`, `?ordering=weight_kg` |
| `GET`, `POST` | `/api/boxes/` | List and create packaging boxes | `?search=Name`, `?is_active=true`, `?ordering=cost` |
| `GET`, `POST` | `/api/orders/` | List and create customer orders | `?ordering=-created_at` |
| `GET`, `POST` | `/api/orders/<id>/recommend-boxes/` | Calculate / retrieve optimal box recommendation | Optional: `{"algorithm_version": "v1"}` |
| `POST` | `/api/orders/<id>/override/` | Log warehouse packer override | Payload: `{"chosen_box_id": 2, "reason": "..."}` |
| `GET` | `/api/recommendations/` | List all recommendation records | `?confidence=high`, `?requires_manual_pack=true`, `?ordering=-total_cost` |
| `GET`, `PUT` | `/api/configs/` | View or adjust safety factor & tolerances | — |

---

## 💡 Example API Requests & Responses

### 1. Request Box Recommendation for an Order

```bash
curl -X POST http://127.0.0.1:8000/api/orders/1/recommend-boxes/ \
  -H "Content-Type: application/json"
```
*(Or simply open `http://127.0.0.1:8000/api/orders/1/recommend-boxes/` directly in your browser)*

**Response (`200 OK` — High Confidence):**
```json
{
  "id": 1,
  "order": 1,
  "algorithm_version": "tier1_tier2_v1",
  "confidence": "high",
  "total_cost": "3.50",
  "requires_manual_pack": false,
  "lines": [
    {
      "id": 1,
      "box": 3,
      "box_name": "Medium Standard (BX-MD-01)",
      "box_cost": "3.50",
      "box_details": {
        "id": 3,
        "name": "Medium Standard (BX-MD-01)",
        "internal_length_cm": "30.00",
        "internal_width_cm": "20.00",
        "internal_height_cm": "15.00",
        "max_weight_kg": "7.00",
        "cost": "3.50",
        "is_active": true,
        "internal_volume_cm3": "9000.00",
        "internal_dimensions": [30.0, 20.0, 15.0]
      },
      "packed_items": [
        {
          "order_item_id": 1,
          "product_sku": "SKU-BOOK-001",
          "quantity": 1
        }
      ]
    }
  ],
  "created_at": "2026-08-28T01:54:51Z"
}
```

---

### 2. Request Box Recommendation for Oversized Edge-Case (Surfboard / Anvil)

```bash
curl -X GET http://127.0.0.1:8000/api/orders/9/recommend-boxes/
```

**Response (`200 OK` — Manual Pack Fallback):**
```json
{
  "id": 9,
  "order": 9,
  "algorithm_version": "tier1_tier2_v1",
  "confidence": "none",
  "total_cost": "0.00",
  "requires_manual_pack": true,
  "lines": [],
  "created_at": "2026-08-28T01:54:51Z"
}
```

---

### 3. Log Warehouse Packer Override

```bash
curl -X POST http://127.0.0.1:8000/api/orders/1/override/ \
  -H "Content-Type: application/json" \
  -d '{
    "chosen_box_id": 2,
    "reason": "Customer added fragile gift wrapping with bubble wrap"
  }'
```

**Response (`201 Created`):**
```json
{
  "id": 1,
  "recommendation": 1,
  "chosen_box": 2,
  "chosen_box_name": "Small Cube (BX-SM-02)",
  "reason": "Customer added fragile gift wrapping with bubble wrap",
  "created_at": "2026-08-28T01:57:44Z"
}
```

---

## 📁 Project Structure

```
Tradexa-Assignment/
├── manage.py
├── requirements.txt
├── README.md
├── box_recommender_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── packing/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── serializers.py
    ├── urls.py
    ├── views.py
    ├── templates/
    │   └── dashboard.html
    ├── management/
    │   └── commands/
    │       ├── seed_boxes.py
    │       ├── seed_products.py
    │       ├── seed_orders.py
    │       └── seed_edge_cases.py
    ├── services/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── filtering.py
    │   ├── fit_check.py
    │   └── recommender.py
    └── tests/
        ├── __init__.py
        ├── test_filtering.py
        ├── test_fit_check.py
        ├── test_recommender.py
        └── test_api.py
```
