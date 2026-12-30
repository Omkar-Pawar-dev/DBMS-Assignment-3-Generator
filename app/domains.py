"""
Thirty pre-defined database domains for DBMS lab assignments.
Each domain has exactly 4 main tables plus 1 dummy table for ALTER/DROP tasks.
"""

from __future__ import annotations

from typing import Any


def _col(
    name: str,
    col_type: str,
    *,
    pk: bool = False,
    auto_increment: bool = False,
    not_null: bool = False,
    unique: bool = False,
    default: str | None = None,
) -> dict[str, Any]:
    """Build a column definition dictionary."""
    return {
        "name": name,
        "type": col_type,
        "primary_key": pk,
        "auto_increment": auto_increment,
        "not_null": not_null,
        "unique": unique,
        "default": default,
    }


def _fk(column: str, ref_table: str, ref_column: str) -> dict[str, str]:
    """Build a foreign-key definition dictionary."""
    return {"column": column, "references_table": ref_table, "references_column": ref_column}


def _table(name: str, columns: list[dict], foreign_keys: list[dict] | None = None) -> dict:
    """Build a table definition dictionary."""
    return {"name": name, "columns": columns, "foreign_keys": foreign_keys or []}


# ---------------------------------------------------------------------------
# Domain definitions â€” 30 distinct logical databases
# ---------------------------------------------------------------------------

DOMAIN_SCHEMAS: dict[str, dict[str, Any]] = {

    "hotel": {
        "display_name": "Hotel Management",
        "main_tables": [
            _table("hotels", [
                _col("hotel_id", "INT", pk=True, auto_increment=True),
                _col("hotel_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("star_rating", "TINYINT", not_null=True),
            ]),
            _table("rooms", [
                _col("room_id", "INT", pk=True, auto_increment=True),
                _col("hotel_id", "INT", not_null=True),
                _col("room_number", "VARCHAR(10)", not_null=True),
                _col("room_type", "VARCHAR(50)", not_null=True),
                _col("price_per_night", "DECIMAL(10,2)", not_null=True),
            ], [_fk("hotel_id", "hotels", "hotel_id")]),
            _table("guests", [
                _col("guest_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("reservations", [
                _col("reservation_id", "INT", pk=True, auto_increment=True),
                _col("room_id", "INT", not_null=True),
                _col("guest_id", "INT", not_null=True),
                _col("check_in", "DATE", not_null=True),
                _col("check_out", "DATE", not_null=True),
                _col("total_cost", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("room_id", "rooms", "room_id"),
                _fk("guest_id", "guests", "guest_id"),
            ]),
        ],
        "dummy_table": _table("hotel_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("created_on", "DATE"),
        ]),
    },

    "library": {
        "display_name": "Library Management",
        "main_tables": [
            _table("libraries", [
                _col("library_id", "INT", pk=True, auto_increment=True),
                _col("library_name", "VARCHAR(120)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("established_year", "SMALLINT"),
            ]),
            _table("books", [
                _col("book_id", "INT", pk=True, auto_increment=True),
                _col("library_id", "INT", not_null=True),
                _col("title", "VARCHAR(150)", not_null=True),
                _col("author", "VARCHAR(100)", not_null=True),
                _col("isbn", "VARCHAR(20)", not_null=True, unique=True),
            ], [_fk("library_id", "libraries", "library_id")]),
            _table("members", [
                _col("member_id", "INT", pk=True, auto_increment=True),
                _col("member_name", "VARCHAR(100)", not_null=True),
                _col("membership_type", "VARCHAR(30)", not_null=True),
                _col("join_date", "DATE", not_null=True),
            ]),
            _table("borrowings", [
                _col("borrow_id", "INT", pk=True, auto_increment=True),
                _col("book_id", "INT", not_null=True),
                _col("member_id", "INT", not_null=True),
                _col("borrow_date", "DATE", not_null=True),
                _col("return_date", "DATE"),
            ], [
                _fk("book_id", "books", "book_id"),
                _fk("member_id", "members", "member_id"),
            ]),
        ],
        "dummy_table": _table("library_logs", [
            _col("log_id", "INT"),
            _col("log_message", "VARCHAR(200)"),
            _col("logged_on", "DATE"),
        ]),
    },

    "hospital": {
        "display_name": "Hospital Management",
        "main_tables": [
            _table("hospitals", [
                _col("hospital_id", "INT", pk=True, auto_increment=True),
                _col("hospital_name", "VARCHAR(120)", not_null=True),
                _col("location", "VARCHAR(100)", not_null=True),
                _col("bed_capacity", "INT", not_null=True),
            ]),
            _table("doctors", [
                _col("doctor_id", "INT", pk=True, auto_increment=True),
                _col("hospital_id", "INT", not_null=True),
                _col("doctor_name", "VARCHAR(100)", not_null=True),
                _col("specialization", "VARCHAR(80)", not_null=True),
                _col("consultation_fee", "DECIMAL(8,2)", not_null=True),
            ], [_fk("hospital_id", "hospitals", "hospital_id")]),
            _table("patients", [
                _col("patient_id", "INT", pk=True, auto_increment=True),
                _col("patient_name", "VARCHAR(100)", not_null=True),
                _col("age", "TINYINT", not_null=True),
                _col("blood_group", "VARCHAR(5)"),
            ]),
            _table("appointments", [
                _col("appointment_id", "INT", pk=True, auto_increment=True),
                _col("doctor_id", "INT", not_null=True),
                _col("patient_id", "INT", not_null=True),
                _col("appointment_date", "DATE", not_null=True),
                _col("status", "VARCHAR(20)", not_null=True),
            ], [
                _fk("doctor_id", "doctors", "doctor_id"),
                _fk("patient_id", "patients", "patient_id"),
            ]),
        ],
        "dummy_table": _table("ward_notes", [
            _col("misc_id", "INT"),
            _col("description", "VARCHAR(200)"),
            _col("recorded_on", "DATE"),
        ]),
    },

    "airline": {
        "display_name": "Airline Reservation",
        "main_tables": [
            _table("airlines", [
                _col("airline_id", "INT", pk=True, auto_increment=True),
                _col("airline_name", "VARCHAR(100)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("fleet_size", "INT", not_null=True),
            ]),
            _table("flights", [
                _col("flight_id", "INT", pk=True, auto_increment=True),
                _col("airline_id", "INT", not_null=True),
                _col("flight_number", "VARCHAR(10)", not_null=True, unique=True),
                _col("origin", "VARCHAR(60)", not_null=True),
                _col("destination", "VARCHAR(60)", not_null=True),
                _col("departure_time", "DATETIME", not_null=True),
            ], [_fk("airline_id", "airlines", "airline_id")]),
            _table("passengers", [
                _col("passenger_id", "INT", pk=True, auto_increment=True),
                _col("passenger_name", "VARCHAR(100)", not_null=True),
                _col("passport_no", "VARCHAR(20)", not_null=True, unique=True),
                _col("nationality", "VARCHAR(50)"),
            ]),
            _table("bookings", [
                _col("booking_id", "INT", pk=True, auto_increment=True),
                _col("flight_id", "INT", not_null=True),
                _col("passenger_id", "INT", not_null=True),
                _col("seat_class", "VARCHAR(20)", not_null=True),
                _col("fare", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("flight_id", "flights", "flight_id"),
                _fk("passenger_id", "passengers", "passenger_id"),
            ]),
        ],
        "dummy_table": _table("flight_notes", [
            _col("buffer_id", "INT"),
            _col("buffer_data", "VARCHAR(200)"),
            _col("buffer_date", "DATE"),
        ]),
    },

    "retail": {
        "display_name": "Retail Store",
        "main_tables": [
            _table("stores", [
                _col("store_id", "INT", pk=True, auto_increment=True),
                _col("store_name", "VARCHAR(100)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("manager_name", "VARCHAR(80)"),
            ]),
            _table("products", [
                _col("product_id", "INT", pk=True, auto_increment=True),
                _col("store_id", "INT", not_null=True),
                _col("product_name", "VARCHAR(120)", not_null=True),
                _col("category", "VARCHAR(50)", not_null=True),
                _col("unit_price", "DECIMAL(10,2)", not_null=True),
            ], [_fk("store_id", "stores", "store_id")]),
            _table("customers", [
                _col("customer_id", "INT", pk=True, auto_increment=True),
                _col("customer_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("loyalty_points", "INT", default="0"),
            ]),
            _table("orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("customer_id", "INT", not_null=True),
                _col("product_id", "INT", not_null=True),
                _col("order_date", "DATE", not_null=True),
                _col("quantity", "INT", not_null=True),
                _col("total_amount", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("customer_id", "customers", "customer_id"),
                _fk("product_id", "products", "product_id"),
            ]),
        ],
        "dummy_table": _table("store_notes", [
            _col("scratch_id", "INT"),
            _col("scratch_note", "VARCHAR(200)"),
            _col("scratch_date", "DATE"),
        ]),
    },

    "university": {
        "display_name": "University Management",
        "main_tables": [
            _table("universities", [
                _col("university_id", "INT", pk=True, auto_increment=True),
                _col("university_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("founded_year", "SMALLINT"),
            ]),
            _table("departments", [
                _col("department_id", "INT", pk=True, auto_increment=True),
                _col("university_id", "INT", not_null=True),
                _col("department_name", "VARCHAR(100)", not_null=True),
                _col("head_of_dept", "VARCHAR(80)"),
            ], [_fk("university_id", "universities", "university_id")]),
            _table("students", [
                _col("student_id", "INT", pk=True, auto_increment=True),
                _col("student_name", "VARCHAR(100)", not_null=True),
                _col("enrollment_year", "SMALLINT", not_null=True),
                _col("gpa", "DECIMAL(3,2)"),
            ]),
            _table("enrollments", [
                _col("enrollment_id", "INT", pk=True, auto_increment=True),
                _col("student_id", "INT", not_null=True),
                _col("department_id", "INT", not_null=True),
                _col("semester", "VARCHAR(20)", not_null=True),
                _col("credits", "TINYINT", not_null=True),
            ], [
                _fk("student_id", "students", "student_id"),
                _fk("department_id", "departments", "department_id"),
            ]),
        ],
        "dummy_table": _table("campus_notes", [
            _col("archive_id", "INT"),
            _col("archive_text", "VARCHAR(200)"),
            _col("archived_on", "DATE"),
        ]),
    },

    "logistics": {
        "display_name": "Logistics & Warehousing",
        "main_tables": [
            _table("warehouses", [
                _col("warehouse_id", "INT", pk=True, auto_increment=True),
                _col("warehouse_name", "VARCHAR(100)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("capacity_sqft", "INT", not_null=True),
            ]),
            _table("shipments", [
                _col("shipment_id", "INT", pk=True, auto_increment=True),
                _col("warehouse_id", "INT", not_null=True),
                _col("tracking_code", "VARCHAR(30)", not_null=True, unique=True),
                _col("weight_kg", "DECIMAL(8,2)", not_null=True),
                _col("dispatch_date", "DATE", not_null=True),
            ], [_fk("warehouse_id", "warehouses", "warehouse_id")]),
            _table("drivers", [
                _col("driver_id", "INT", pk=True, auto_increment=True),
                _col("driver_name", "VARCHAR(100)", not_null=True),
                _col("license_no", "VARCHAR(20)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("deliveries", [
                _col("delivery_id", "INT", pk=True, auto_increment=True),
                _col("shipment_id", "INT", not_null=True),
                _col("driver_id", "INT", not_null=True),
                _col("delivery_date", "DATE", not_null=True),
                _col("status", "VARCHAR(20)", not_null=True),
            ], [
                _fk("shipment_id", "shipments", "shipment_id"),
                _fk("driver_id", "drivers", "driver_id"),
            ]),
        ],
        "dummy_table": _table("warehouse_notes", [
            _col("stage_id", "INT"),
            _col("stage_info", "VARCHAR(200)"),
            _col("staged_on", "DATE"),
        ]),
    },

    "real_estate": {
        "display_name": "Real Estate Agency",
        "main_tables": [
            _table("agencies", [
                _col("agency_id", "INT", pk=True, auto_increment=True),
                _col("agency_name", "VARCHAR(120)", not_null=True),
                _col("license_no", "VARCHAR(30)", not_null=True, unique=True),
                _col("city", "VARCHAR(60)", not_null=True),
            ]),
            _table("properties", [
                _col("property_id", "INT", pk=True, auto_increment=True),
                _col("agency_id", "INT", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("property_type", "VARCHAR(40)", not_null=True),
                _col("listing_price", "DECIMAL(12,2)", not_null=True),
            ], [_fk("agency_id", "agencies", "agency_id")]),
            _table("clients", [
                _col("client_id", "INT", pk=True, auto_increment=True),
                _col("client_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("budget", "DECIMAL(12,2)"),
            ]),
            _table("transactions", [
                _col("transaction_id", "INT", pk=True, auto_increment=True),
                _col("property_id", "INT", not_null=True),
                _col("client_id", "INT", not_null=True),
                _col("sale_date", "DATE", not_null=True),
                _col("final_price", "DECIMAL(12,2)", not_null=True),
            ], [
                _fk("property_id", "properties", "property_id"),
                _fk("client_id", "clients", "client_id"),
            ]),
        ],
        "dummy_table": _table("listing_notes", [
            _col("draft_id", "INT"),
            _col("draft_note", "VARCHAR(200)"),
            _col("drafted_on", "DATE"),
        ]),
    },

    "pharmacy": {
        "display_name": "Pharmacy Management",
        "main_tables": [
            _table("pharmacies", [
                _col("pharmacy_id", "INT", pk=True, auto_increment=True),
                _col("pharmacy_name", "VARCHAR(120)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("license_no", "VARCHAR(30)", not_null=True, unique=True),
            ]),
            _table("medicines", [
                _col("medicine_id", "INT", pk=True, auto_increment=True),
                _col("pharmacy_id", "INT", not_null=True),
                _col("medicine_name", "VARCHAR(120)", not_null=True),
                _col("dosage", "VARCHAR(30)", not_null=True),
                _col("unit_price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("pharmacy_id", "pharmacies", "pharmacy_id")]),
            _table("customers", [
                _col("customer_id", "INT", pk=True, auto_increment=True),
                _col("customer_name", "VARCHAR(100)", not_null=True),
                _col("phone", "VARCHAR(20)"),
                _col("insurance_id", "VARCHAR(30)"),
            ]),
            _table("prescriptions", [
                _col("prescription_id", "INT", pk=True, auto_increment=True),
                _col("medicine_id", "INT", not_null=True),
                _col("customer_id", "INT", not_null=True),
                _col("prescribed_date", "DATE", not_null=True),
                _col("quantity", "INT", not_null=True),
            ], [
                _fk("medicine_id", "medicines", "medicine_id"),
                _fk("customer_id", "customers", "customer_id"),
            ]),
        ],
        "dummy_table": _table("pharma_notes", [
            _col("hold_id", "INT"),
            _col("hold_reason", "VARCHAR(200)"),
            _col("held_on", "DATE"),
        ]),
    },

    "cinema": {
        "display_name": "Cinema Ticketing",
        "main_tables": [
            _table("cinemas", [
                _col("cinema_id", "INT", pk=True, auto_increment=True),
                _col("cinema_name", "VARCHAR(120)", not_null=True),
                _col("location", "VARCHAR(100)", not_null=True),
                _col("total_screens", "TINYINT", not_null=True),
            ]),
            _table("movies", [
                _col("movie_id", "INT", pk=True, auto_increment=True),
                _col("cinema_id", "INT", not_null=True),
                _col("title", "VARCHAR(150)", not_null=True),
                _col("genre", "VARCHAR(40)", not_null=True),
                _col("duration_min", "SMALLINT", not_null=True),
            ], [_fk("cinema_id", "cinemas", "cinema_id")]),
            _table("screens", [
                _col("screen_id", "INT", pk=True, auto_increment=True),
                _col("cinema_id", "INT", not_null=True),
                _col("screen_number", "TINYINT", not_null=True),
                _col("seat_capacity", "SMALLINT", not_null=True),
            ], [_fk("cinema_id", "cinemas", "cinema_id")]),
            _table("tickets", [
                _col("ticket_id", "INT", pk=True, auto_increment=True),
                _col("movie_id", "INT", not_null=True),
                _col("screen_id", "INT", not_null=True),
                _col("show_date", "DATE", not_null=True),
                _col("ticket_price", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("movie_id", "movies", "movie_id"),
                _fk("screen_id", "screens", "screen_id"),
            ]),
        ],
        "dummy_table": _table("show_notes", [
            _col("queue_id", "INT"),
            _col("queue_info", "VARCHAR(200)"),
            _col("queued_on", "DATE"),
        ]),
    },

    "restaurant": {
        "display_name": "Restaurant Management",
        "main_tables": [
            _table("restaurants", [
                _col("restaurant_id", "INT", pk=True, auto_increment=True),
                _col("restaurant_name", "VARCHAR(120)", not_null=True),
                _col("cuisine_type", "VARCHAR(50)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
            ]),
            _table("menu_items", [
                _col("item_id", "INT", pk=True, auto_increment=True),
                _col("restaurant_id", "INT", not_null=True),
                _col("item_name", "VARCHAR(100)", not_null=True),
                _col("category", "VARCHAR(40)", not_null=True),
                _col("price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("restaurant_id", "restaurants", "restaurant_id")]),
            _table("diners", [
                _col("diner_id", "INT", pk=True, auto_increment=True),
                _col("diner_name", "VARCHAR(100)", not_null=True),
                _col("phone", "VARCHAR(20)"),
                _col("email", "VARCHAR(120)", unique=True),
            ]),
            _table("food_orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("diner_id", "INT", not_null=True),
                _col("item_id", "INT", not_null=True),
                _col("order_date", "DATE", not_null=True),
                _col("quantity", "TINYINT", not_null=True),
            ], [
                _fk("diner_id", "diners", "diner_id"),
                _fk("item_id", "menu_items", "item_id"),
            ]),
        ],
        "dummy_table": _table("kitchen_notes", [
            _col("pad_id", "INT"),
            _col("pad_text", "VARCHAR(200)"),
            _col("padded_on", "DATE"),
        ]),
    },

    "bank": {
        "display_name": "Banking System",
        "main_tables": [
            _table("banks", [
                _col("bank_id", "INT", pk=True, auto_increment=True),
                _col("bank_name", "VARCHAR(120)", not_null=True),
                _col("swift_code", "VARCHAR(15)", not_null=True, unique=True),
                _col("headquarters", "VARCHAR(80)", not_null=True),
            ]),
            _table("accounts", [
                _col("account_id", "INT", pk=True, auto_increment=True),
                _col("bank_id", "INT", not_null=True),
                _col("account_number", "VARCHAR(20)", not_null=True, unique=True),
                _col("account_type", "VARCHAR(30)", not_null=True),
                _col("balance", "DECIMAL(14,2)", not_null=True),
            ], [_fk("bank_id", "banks", "bank_id")]),
            _table("bank_customers", [
                _col("customer_id", "INT", pk=True, auto_increment=True),
                _col("customer_name", "VARCHAR(100)", not_null=True),
                _col("national_id", "VARCHAR(20)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("bank_transactions", [
                _col("txn_id", "INT", pk=True, auto_increment=True),
                _col("account_id", "INT", not_null=True),
                _col("customer_id", "INT", not_null=True),
                _col("txn_date", "DATE", not_null=True),
                _col("amount", "DECIMAL(14,2)", not_null=True),
                _col("txn_type", "VARCHAR(20)", not_null=True),
            ], [
                _fk("account_id", "accounts", "account_id"),
                _fk("customer_id", "bank_customers", "customer_id"),
            ]),
        ],
        "dummy_table": _table("branch_notes", [
            _col("scratch_id", "INT"),
            _col("scratch_data", "VARCHAR(200)"),
            _col("scratched_on", "DATE"),
        ]),
    },

    "insurance": {
        "display_name": "Insurance Management",
        "main_tables": [
            _table("insurers", [
                _col("insurer_id", "INT", pk=True, auto_increment=True),
                _col("insurer_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("rating", "DECIMAL(3,1)"),
            ]),
            _table("policies", [
                _col("policy_id", "INT", pk=True, auto_increment=True),
                _col("insurer_id", "INT", not_null=True),
                _col("policy_number", "VARCHAR(30)", not_null=True, unique=True),
                _col("policy_type", "VARCHAR(40)", not_null=True),
                _col("premium", "DECIMAL(10,2)", not_null=True),
            ], [_fk("insurer_id", "insurers", "insurer_id")]),
            _table("policyholders", [
                _col("holder_id", "INT", pk=True, auto_increment=True),
                _col("holder_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("date_of_birth", "DATE"),
            ]),
            _table("claims", [
                _col("claim_id", "INT", pk=True, auto_increment=True),
                _col("policy_id", "INT", not_null=True),
                _col("holder_id", "INT", not_null=True),
                _col("claim_date", "DATE", not_null=True),
                _col("claim_amount", "DECIMAL(12,2)", not_null=True),
            ], [
                _fk("policy_id", "policies", "policy_id"),
                _fk("holder_id", "policyholders", "holder_id"),
            ]),
        ],
        "dummy_table": _table("policy_notes", [
            _col("draft_id", "INT"),
            _col("draft_note", "VARCHAR(200)"),
            _col("drafted_on", "DATE"),
        ]),
    },

    "gym": {
        "display_name": "Gym & Fitness Center",
        "main_tables": [
            _table("gyms", [
                _col("gym_id", "INT", pk=True, auto_increment=True),
                _col("gym_name", "VARCHAR(120)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("opening_hour", "TINYINT", not_null=True),
            ]),
            _table("trainers", [
                _col("trainer_id", "INT", pk=True, auto_increment=True),
                _col("gym_id", "INT", not_null=True),
                _col("trainer_name", "VARCHAR(100)", not_null=True),
                _col("specialty", "VARCHAR(60)", not_null=True),
                _col("hourly_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("gym_id", "gyms", "gym_id")]),
            _table("gym_members", [
                _col("member_id", "INT", pk=True, auto_increment=True),
                _col("member_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("join_date", "DATE", not_null=True),
            ]),
            _table("memberships", [
                _col("membership_id", "INT", pk=True, auto_increment=True),
                _col("member_id", "INT", not_null=True),
                _col("trainer_id", "INT", not_null=True),
                _col("plan_type", "VARCHAR(30)", not_null=True),
                _col("monthly_fee", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("member_id", "gym_members", "member_id"),
                _fk("trainer_id", "trainers", "trainer_id"),
            ]),
        ],
        "dummy_table": _table("gym_notes", [
            _col("note_id", "INT"),
            _col("note_body", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "car_rental": {
        "display_name": "Car Rental Service",
        "main_tables": [
            _table("rental_companies", [
                _col("company_id", "INT", pk=True, auto_increment=True),
                _col("company_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("contact_phone", "VARCHAR(20)"),
            ]),
            _table("vehicles", [
                _col("vehicle_id", "INT", pk=True, auto_increment=True),
                _col("company_id", "INT", not_null=True),
                _col("make", "VARCHAR(50)", not_null=True),
                _col("model", "VARCHAR(50)", not_null=True),
                _col("daily_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("company_id", "rental_companies", "company_id")]),
            _table("renters", [
                _col("renter_id", "INT", pk=True, auto_increment=True),
                _col("renter_name", "VARCHAR(100)", not_null=True),
                _col("license_no", "VARCHAR(20)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("rentals", [
                _col("rental_id", "INT", pk=True, auto_increment=True),
                _col("vehicle_id", "INT", not_null=True),
                _col("renter_id", "INT", not_null=True),
                _col("start_date", "DATE", not_null=True),
                _col("end_date", "DATE", not_null=True),
                _col("total_cost", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("vehicle_id", "vehicles", "vehicle_id"),
                _fk("renter_id", "renters", "renter_id"),
            ]),
        ],
        "dummy_table": _table("fleet_notes", [
            _col("buffer_id", "INT"),
            _col("buffer_text", "VARCHAR(200)"),
            _col("buffered_on", "DATE"),
        ]),
    },

    "museum": {
        "display_name": "Museum Management",
        "main_tables": [
            _table("museums", [
                _col("museum_id", "INT", pk=True, auto_increment=True),
                _col("museum_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("established_year", "SMALLINT"),
            ]),
            _table("exhibits", [
                _col("exhibit_id", "INT", pk=True, auto_increment=True),
                _col("museum_id", "INT", not_null=True),
                _col("exhibit_name", "VARCHAR(120)", not_null=True),
                _col("era", "VARCHAR(50)"),
                _col("admission_fee", "DECIMAL(8,2)", not_null=True),
            ], [_fk("museum_id", "museums", "museum_id")]),
            _table("visitors", [
                _col("visitor_id", "INT", pk=True, auto_increment=True),
                _col("visitor_name", "VARCHAR(100)", not_null=True),
                _col("nationality", "VARCHAR(50)"),
                _col("visit_date", "DATE", not_null=True),
            ]),
            _table("tours", [
                _col("tour_id", "INT", pk=True, auto_increment=True),
                _col("exhibit_id", "INT", not_null=True),
                _col("visitor_id", "INT", not_null=True),
                _col("tour_time", "TIME", not_null=True),
                _col("guide_name", "VARCHAR(80)", not_null=True),
            ], [
                _fk("exhibit_id", "exhibits", "exhibit_id"),
                _fk("visitor_id", "visitors", "visitor_id"),
            ]),
        ],
        "dummy_table": _table("gallery_notes", [
            _col("stage_id", "INT"),
            _col("stage_note", "VARCHAR(200)"),
            _col("staged_on", "DATE"),
        ]),
    },

    "parking": {
        "display_name": "Parking Lot Management",
        "main_tables": [
            _table("parking_lots", [
                _col("lot_id", "INT", pk=True, auto_increment=True),
                _col("lot_name", "VARCHAR(100)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("total_capacity", "INT", not_null=True),
            ]),
            _table("parking_spots", [
                _col("spot_id", "INT", pk=True, auto_increment=True),
                _col("lot_id", "INT", not_null=True),
                _col("spot_number", "VARCHAR(10)", not_null=True),
                _col("spot_type", "VARCHAR(20)", not_null=True),
                _col("hourly_rate", "DECIMAL(6,2)", not_null=True),
            ], [_fk("lot_id", "parking_lots", "lot_id")]),
            _table("parked_vehicles", [
                _col("vehicle_id", "INT", pk=True, auto_increment=True),
                _col("license_plate", "VARCHAR(15)", not_null=True, unique=True),
                _col("vehicle_type", "VARCHAR(30)", not_null=True),
                _col("owner_name", "VARCHAR(100)", not_null=True),
            ]),
            _table("parking_sessions", [
                _col("session_id", "INT", pk=True, auto_increment=True),
                _col("spot_id", "INT", not_null=True),
                _col("vehicle_id", "INT", not_null=True),
                _col("entry_time", "DATETIME", not_null=True),
                _col("exit_time", "DATETIME"),
                _col("fee_charged", "DECIMAL(8,2)"),
            ], [
                _fk("spot_id", "parking_spots", "spot_id"),
                _fk("vehicle_id", "parked_vehicles", "vehicle_id"),
            ]),
        ],
        "dummy_table": _table("lot_notes", [
            _col("hold_id", "INT"),
            _col("hold_reason", "VARCHAR(200)"),
            _col("held_on", "DATE"),
        ]),
    },

    "telecom": {
        "display_name": "Telecom Services",
        "main_tables": [
            _table("providers", [
                _col("provider_id", "INT", pk=True, auto_increment=True),
                _col("provider_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("network_type", "VARCHAR(20)", not_null=True),
            ]),
            _table("plans", [
                _col("plan_id", "INT", pk=True, auto_increment=True),
                _col("provider_id", "INT", not_null=True),
                _col("plan_name", "VARCHAR(80)", not_null=True),
                _col("data_gb", "INT", not_null=True),
                _col("monthly_cost", "DECIMAL(8,2)", not_null=True),
            ], [_fk("provider_id", "providers", "provider_id")]),
            _table("subscribers", [
                _col("subscriber_id", "INT", pk=True, auto_increment=True),
                _col("subscriber_name", "VARCHAR(100)", not_null=True),
                _col("phone_number", "VARCHAR(20)", not_null=True, unique=True),
                _col("activation_date", "DATE", not_null=True),
            ]),
            _table("bills", [
                _col("bill_id", "INT", pk=True, auto_increment=True),
                _col("subscriber_id", "INT", not_null=True),
                _col("plan_id", "INT", not_null=True),
                _col("bill_date", "DATE", not_null=True),
                _col("amount_due", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("subscriber_id", "subscribers", "subscriber_id"),
                _fk("plan_id", "plans", "plan_id"),
            ]),
        ],
        "dummy_table": _table("network_notes", [
            _col("queue_id", "INT"),
            _col("queue_data", "VARCHAR(200)"),
            _col("queued_on", "DATE"),
        ]),
    },

    "veterinary": {
        "display_name": "Veterinary Clinic",
        "main_tables": [
            _table("clinics", [
                _col("clinic_id", "INT", pk=True, auto_increment=True),
                _col("clinic_name", "VARCHAR(120)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("vets", [
                _col("vet_id", "INT", pk=True, auto_increment=True),
                _col("clinic_id", "INT", not_null=True),
                _col("vet_name", "VARCHAR(100)", not_null=True),
                _col("specialization", "VARCHAR(60)", not_null=True),
                _col("consultation_fee", "DECIMAL(8,2)", not_null=True),
            ], [_fk("clinic_id", "clinics", "clinic_id")]),
            _table("pets", [
                _col("pet_id", "INT", pk=True, auto_increment=True),
                _col("pet_name", "VARCHAR(60)", not_null=True),
                _col("species", "VARCHAR(30)", not_null=True),
                _col("owner_name", "VARCHAR(100)", not_null=True),
            ]),
            _table("treatments", [
                _col("treatment_id", "INT", pk=True, auto_increment=True),
                _col("pet_id", "INT", not_null=True),
                _col("vet_id", "INT", not_null=True),
                _col("treatment_date", "DATE", not_null=True),
                _col("diagnosis", "VARCHAR(200)", not_null=True),
                _col("cost", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("pet_id", "pets", "pet_id"),
                _fk("vet_id", "vets", "vet_id"),
            ]),
        ],
        "dummy_table": _table("clinic_notes", [
            _col("scratch_id", "INT"),
            _col("scratch_note", "VARCHAR(200)"),
            _col("scratched_on", "DATE"),
        ]),
    },

    "school": {
        "display_name": "School Administration",
        "main_tables": [
            _table("schools", [
                _col("school_id", "INT", pk=True, auto_increment=True),
                _col("school_name", "VARCHAR(120)", not_null=True),
                _col("district", "VARCHAR(80)", not_null=True),
                _col("established_year", "SMALLINT"),
            ]),
            _table("teachers", [
                _col("teacher_id", "INT", pk=True, auto_increment=True),
                _col("school_id", "INT", not_null=True),
                _col("teacher_name", "VARCHAR(100)", not_null=True),
                _col("subject", "VARCHAR(50)", not_null=True),
                _col("salary", "DECIMAL(10,2)", not_null=True),
            ], [_fk("school_id", "schools", "school_id")]),
            _table("pupils", [
                _col("pupil_id", "INT", pk=True, auto_increment=True),
                _col("pupil_name", "VARCHAR(100)", not_null=True),
                _col("grade_level", "TINYINT", not_null=True),
                _col("enrollment_date", "DATE", not_null=True),
            ]),
            _table("class_sessions", [
                _col("session_id", "INT", pk=True, auto_increment=True),
                _col("teacher_id", "INT", not_null=True),
                _col("pupil_id", "INT", not_null=True),
                _col("session_date", "DATE", not_null=True),
                _col("topic", "VARCHAR(100)", not_null=True),
            ], [
                _fk("teacher_id", "teachers", "teacher_id"),
                _fk("pupil_id", "pupils", "pupil_id"),
            ]),
        ],
        "dummy_table": _table("class_notes", [
            _col("pad_id", "INT"),
            _col("pad_text", "VARCHAR(200)"),
            _col("padded_on", "DATE"),
        ]),
    },

    "agriculture": {
        "display_name": "Agriculture & Farming",
        "main_tables": [
            _table("farms", [
                _col("farm_id", "INT", pk=True, auto_increment=True),
                _col("farm_name", "VARCHAR(120)", not_null=True),
                _col("location", "VARCHAR(100)", not_null=True),
                _col("acreage", "DECIMAL(10,2)", not_null=True),
            ]),
            _table("crops", [
                _col("crop_id", "INT", pk=True, auto_increment=True),
                _col("farm_id", "INT", not_null=True),
                _col("crop_name", "VARCHAR(80)", not_null=True),
                _col("season", "VARCHAR(20)", not_null=True),
                _col("yield_tons", "DECIMAL(8,2)", not_null=True),
            ], [_fk("farm_id", "farms", "farm_id")]),
            _table("buyers", [
                _col("buyer_id", "INT", pk=True, auto_increment=True),
                _col("buyer_name", "VARCHAR(100)", not_null=True),
                _col("company", "VARCHAR(100)"),
                _col("contact_email", "VARCHAR(120)", unique=True),
            ]),
            _table("crop_sales", [
                _col("sale_id", "INT", pk=True, auto_increment=True),
                _col("crop_id", "INT", not_null=True),
                _col("buyer_id", "INT", not_null=True),
                _col("sale_date", "DATE", not_null=True),
                _col("quantity_tons", "DECIMAL(8,2)", not_null=True),
                _col("total_price", "DECIMAL(12,2)", not_null=True),
            ], [
                _fk("crop_id", "crops", "crop_id"),
                _fk("buyer_id", "buyers", "buyer_id"),
            ]),
        ],
        "dummy_table": _table("harvest_notes", [
            _col("stage_id", "INT"),
            _col("stage_info", "VARCHAR(200)"),
            _col("staged_on", "DATE"),
        ]),
    },

    "publishing": {
        "display_name": "Book Publishing House",
        "main_tables": [
            _table("publishers", [
                _col("publisher_id", "INT", pk=True, auto_increment=True),
                _col("publisher_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("founded_year", "SMALLINT"),
            ]),
            _table("authors", [
                _col("author_id", "INT", pk=True, auto_increment=True),
                _col("publisher_id", "INT", not_null=True),
                _col("author_name", "VARCHAR(100)", not_null=True),
                _col("genre", "VARCHAR(40)", not_null=True),
            ], [_fk("publisher_id", "publishers", "publisher_id")]),
            _table("published_books", [
                _col("book_id", "INT", pk=True, auto_increment=True),
                _col("title", "VARCHAR(150)", not_null=True),
                _col("isbn", "VARCHAR(20)", not_null=True, unique=True),
                _col("page_count", "SMALLINT", not_null=True),
            ]),
            _table("publishing_contracts", [
                _col("contract_id", "INT", pk=True, auto_increment=True),
                _col("author_id", "INT", not_null=True),
                _col("book_id", "INT", not_null=True),
                _col("sign_date", "DATE", not_null=True),
                _col("royalty_pct", "DECIMAL(5,2)", not_null=True),
            ], [
                _fk("author_id", "authors", "author_id"),
                _fk("book_id", "published_books", "book_id"),
            ]),
        ],
        "dummy_table": _table("manuscript_notes", [
            _col("draft_id", "INT"),
            _col("draft_text", "VARCHAR(200)"),
            _col("drafted_on", "DATE"),
        ]),
    },

    "event": {
        "display_name": "Event Management",
        "main_tables": [
            _table("venues", [
                _col("venue_id", "INT", pk=True, auto_increment=True),
                _col("venue_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("capacity", "INT", not_null=True),
            ]),
            _table("events", [
                _col("event_id", "INT", pk=True, auto_increment=True),
                _col("venue_id", "INT", not_null=True),
                _col("event_name", "VARCHAR(120)", not_null=True),
                _col("event_date", "DATE", not_null=True),
                _col("ticket_price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("venue_id", "venues", "venue_id")]),
            _table("attendees", [
                _col("attendee_id", "INT", pk=True, auto_increment=True),
                _col("attendee_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("registrations", [
                _col("registration_id", "INT", pk=True, auto_increment=True),
                _col("event_id", "INT", not_null=True),
                _col("attendee_id", "INT", not_null=True),
                _col("registration_date", "DATE", not_null=True),
                _col("seats_booked", "TINYINT", not_null=True),
            ], [
                _fk("event_id", "events", "event_id"),
                _fk("attendee_id", "attendees", "attendee_id"),
            ]),
        ],
        "dummy_table": _table("event_notes", [
            _col("buffer_id", "INT"),
            _col("buffer_note", "VARCHAR(200)"),
            _col("buffered_on", "DATE"),
        ]),
    },

    "courier": {
        "display_name": "Courier & Delivery Service",
        "main_tables": [
            _table("courier_companies", [
                _col("company_id", "INT", pk=True, auto_increment=True),
                _col("company_name", "VARCHAR(120)", not_null=True),
                _col("hub_city", "VARCHAR(60)", not_null=True),
                _col("fleet_count", "INT", not_null=True),
            ]),
            _table("packages", [
                _col("package_id", "INT", pk=True, auto_increment=True),
                _col("company_id", "INT", not_null=True),
                _col("tracking_no", "VARCHAR(30)", not_null=True, unique=True),
                _col("weight_kg", "DECIMAL(8,2)", not_null=True),
                _col("destination", "VARCHAR(100)", not_null=True),
            ], [_fk("company_id", "courier_companies", "company_id")]),
            _table("senders", [
                _col("sender_id", "INT", pk=True, auto_increment=True),
                _col("sender_name", "VARCHAR(100)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("package_deliveries", [
                _col("delivery_id", "INT", pk=True, auto_increment=True),
                _col("package_id", "INT", not_null=True),
                _col("sender_id", "INT", not_null=True),
                _col("dispatch_date", "DATE", not_null=True),
                _col("delivery_status", "VARCHAR(20)", not_null=True),
            ], [
                _fk("package_id", "packages", "package_id"),
                _fk("sender_id", "senders", "sender_id"),
            ]),
        ],
        "dummy_table": _table("parcel_notes", [
            _col("hold_id", "INT"),
            _col("hold_info", "VARCHAR(200)"),
            _col("held_on", "DATE"),
        ]),
    },

    "music": {
        "display_name": "Music Studio",
        "main_tables": [
            _table("studios", [
                _col("studio_id", "INT", pk=True, auto_increment=True),
                _col("studio_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("hourly_rate", "DECIMAL(8,2)", not_null=True),
            ]),
            _table("artists", [
                _col("artist_id", "INT", pk=True, auto_increment=True),
                _col("studio_id", "INT", not_null=True),
                _col("artist_name", "VARCHAR(100)", not_null=True),
                _col("genre", "VARCHAR(40)", not_null=True),
            ], [_fk("studio_id", "studios", "studio_id")]),
            _table("albums", [
                _col("album_id", "INT", pk=True, auto_increment=True),
                _col("album_title", "VARCHAR(120)", not_null=True),
                _col("release_year", "SMALLINT", not_null=True),
                _col("label", "VARCHAR(80)"),
            ]),
            _table("tracks", [
                _col("track_id", "INT", pk=True, auto_increment=True),
                _col("album_id", "INT", not_null=True),
                _col("artist_id", "INT", not_null=True),
                _col("track_title", "VARCHAR(120)", not_null=True),
                _col("duration_sec", "SMALLINT", not_null=True),
            ], [
                _fk("album_id", "albums", "album_id"),
                _fk("artist_id", "artists", "artist_id"),
            ]),
        ],
        "dummy_table": _table("session_notes", [
            _col("scratch_id", "INT"),
            _col("scratch_data", "VARCHAR(200)"),
            _col("scratched_on", "DATE"),
        ]),
    },

    "photography": {
        "display_name": "Photography Studio",
        "main_tables": [
            _table("photo_studios", [
                _col("studio_id", "INT", pk=True, auto_increment=True),
                _col("studio_name", "VARCHAR(120)", not_null=True),
                _col("address", "VARCHAR(200)", not_null=True),
                _col("equipment_count", "INT", not_null=True),
            ]),
            _table("photographers", [
                _col("photographer_id", "INT", pk=True, auto_increment=True),
                _col("studio_id", "INT", not_null=True),
                _col("photographer_name", "VARCHAR(100)", not_null=True),
                _col("specialty", "VARCHAR(60)", not_null=True),
                _col("session_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("studio_id", "photo_studios", "studio_id")]),
            _table("photo_clients", [
                _col("client_id", "INT", pk=True, auto_increment=True),
                _col("client_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("photo_sessions", [
                _col("session_id", "INT", pk=True, auto_increment=True),
                _col("photographer_id", "INT", not_null=True),
                _col("client_id", "INT", not_null=True),
                _col("session_date", "DATE", not_null=True),
                _col("session_type", "VARCHAR(40)", not_null=True),
                _col("fee", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("photographer_id", "photographers", "photographer_id"),
                _fk("client_id", "photo_clients", "client_id"),
            ]),
        ],
        "dummy_table": _table("shoot_notes", [
            _col("pad_id", "INT"),
            _col("pad_note", "VARCHAR(200)"),
            _col("padded_on", "DATE"),
        ]),
    },

    "construction": {
        "display_name": "Construction Company",
        "main_tables": [
            _table("construction_firms", [
                _col("firm_id", "INT", pk=True, auto_increment=True),
                _col("firm_name", "VARCHAR(120)", not_null=True),
                _col("license_no", "VARCHAR(30)", not_null=True, unique=True),
                _col("headquarters", "VARCHAR(80)", not_null=True),
            ]),
            _table("projects", [
                _col("project_id", "INT", pk=True, auto_increment=True),
                _col("firm_id", "INT", not_null=True),
                _col("project_name", "VARCHAR(120)", not_null=True),
                _col("budget", "DECIMAL(14,2)", not_null=True),
                _col("start_date", "DATE", not_null=True),
            ], [_fk("firm_id", "construction_firms", "firm_id")]),
            _table("workers", [
                _col("worker_id", "INT", pk=True, auto_increment=True),
                _col("worker_name", "VARCHAR(100)", not_null=True),
                _col("trade", "VARCHAR(50)", not_null=True),
                _col("hourly_wage", "DECIMAL(8,2)", not_null=True),
            ]),
            _table("assignments", [
                _col("assignment_id", "INT", pk=True, auto_increment=True),
                _col("project_id", "INT", not_null=True),
                _col("worker_id", "INT", not_null=True),
                _col("assigned_date", "DATE", not_null=True),
                _col("hours_logged", "DECIMAL(6,1)", not_null=True),
            ], [
                _fk("project_id", "projects", "project_id"),
                _fk("worker_id", "workers", "worker_id"),
            ]),
        ],
        "dummy_table": _table("site_notes", [
            _col("draft_id", "INT"),
            _col("draft_note", "VARCHAR(200)"),
            _col("drafted_on", "DATE"),
        ]),
    },

    "tourism": {
        "display_name": "Tourism Agency",
        "main_tables": [
            _table("travel_agencies", [
                _col("agency_id", "INT", pk=True, auto_increment=True),
                _col("agency_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(60)", not_null=True),
                _col("rating", "DECIMAL(3,1)"),
            ]),
            _table("destinations", [
                _col("destination_id", "INT", pk=True, auto_increment=True),
                _col("agency_id", "INT", not_null=True),
                _col("destination_name", "VARCHAR(100)", not_null=True),
                _col("country", "VARCHAR(60)", not_null=True),
                _col("base_price", "DECIMAL(10,2)", not_null=True),
            ], [_fk("agency_id", "travel_agencies", "agency_id")]),
            _table("tourists", [
                _col("tourist_id", "INT", pk=True, auto_increment=True),
                _col("tourist_name", "VARCHAR(100)", not_null=True),
                _col("passport_no", "VARCHAR(20)", not_null=True, unique=True),
                _col("nationality", "VARCHAR(50)"),
            ]),
            _table("tour_packages", [
                _col("package_id", "INT", pk=True, auto_increment=True),
                _col("destination_id", "INT", not_null=True),
                _col("tourist_id", "INT", not_null=True),
                _col("departure_date", "DATE", not_null=True),
                _col("duration_days", "TINYINT", not_null=True),
                _col("package_cost", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("destination_id", "destinations", "destination_id"),
                _fk("tourist_id", "tourists", "tourist_id"),
            ]),
        ],
        "dummy_table": _table("tour_notes", [
            _col("buffer_id", "INT"),
            _col("buffer_text", "VARCHAR(200)"),
            _col("buffered_on", "DATE"),
        ]),
    },

    "hr": {
        "display_name": "Human Resources Management",
        "main_tables": [
            _table("companies", [
                _col("company_id", "INT", pk=True, auto_increment=True),
                _col("company_name", "VARCHAR(120)", not_null=True),
                _col("industry", "VARCHAR(60)", not_null=True),
                _col("employee_count", "INT", not_null=True),
            ]),
            _table("hr_departments", [
                _col("dept_id", "INT", pk=True, auto_increment=True),
                _col("company_id", "INT", not_null=True),
                _col("dept_name", "VARCHAR(80)", not_null=True),
                _col("budget", "DECIMAL(12,2)", not_null=True),
            ], [_fk("company_id", "companies", "company_id")]),
            _table("employees", [
                _col("employee_id", "INT", pk=True, auto_increment=True),
                _col("employee_name", "VARCHAR(100)", not_null=True),
                _col("job_title", "VARCHAR(80)", not_null=True),
                _col("hire_date", "DATE", not_null=True),
                _col("salary", "DECIMAL(10,2)", not_null=True),
            ]),
            _table("payroll", [
                _col("payroll_id", "INT", pk=True, auto_increment=True),
                _col("employee_id", "INT", not_null=True),
                _col("dept_id", "INT", not_null=True),
                _col("pay_date", "DATE", not_null=True),
                _col("gross_pay", "DECIMAL(10,2)", not_null=True),
                _col("deductions", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("employee_id", "employees", "employee_id"),
                _fk("dept_id", "hr_departments", "dept_id"),
            ]),
        ],
        "dummy_table": _table("staff_notes", [
            _col("scratch_id", "INT"),
            _col("scratch_note", "VARCHAR(200)"),
            _col("scratched_on", "DATE"),
        ]),
    },

    "ecommerce": {
        "display_name": "E-Commerce Platform",
        "main_tables": [
            _table("platforms", [
                _col("platform_id", "INT", pk=True, auto_increment=True),
                _col("platform_name", "VARCHAR(120)", not_null=True),
                _col("url", "VARCHAR(150)", not_null=True, unique=True),
                _col("launch_year", "SMALLINT"),
            ]),
            _table("sellers", [
                _col("seller_id", "INT", pk=True, auto_increment=True),
                _col("platform_id", "INT", not_null=True),
                _col("seller_name", "VARCHAR(100)", not_null=True),
                _col("rating", "DECIMAL(3,1)"),
            ], [_fk("platform_id", "platforms", "platform_id")]),
            _table("listed_products", [
                _col("product_id", "INT", pk=True, auto_increment=True),
                _col("product_name", "VARCHAR(120)", not_null=True),
                _col("category", "VARCHAR(50)", not_null=True),
                _col("price", "DECIMAL(10,2)", not_null=True),
            ]),
            _table("ecom_orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("seller_id", "INT", not_null=True),
                _col("product_id", "INT", not_null=True),
                _col("order_date", "DATE", not_null=True),
                _col("quantity", "INT", not_null=True),
                _col("order_total", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("seller_id", "sellers", "seller_id"),
                _fk("product_id", "listed_products", "product_id"),
            ]),
        ],
        "dummy_table": _table("catalog_notes", [
            _col("stage_id", "INT"),
            _col("stage_info", "VARCHAR(200)"),
            _col("staged_on", "DATE"),
        ]),
    },

    "sports_league": {
        "display_name": "Sports League",
        "main_tables": [
            _table("leagues", [
                _col("league_id", "INT", pk=True, auto_increment=True),
                _col("league_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(80)", not_null=True),
                _col("founded_year", "SMALLINT"),
            ]),
            _table("teams", [
                _col("team_id", "INT", pk=True, auto_increment=True),
                _col("league_id", "INT", not_null=True),
                _col("team_name", "VARCHAR(100)", not_null=True),
                _col("points", "INT", not_null=True),
            ], [_fk("league_id", "leagues", "league_id")]),
            _table("stadiums", [
                _col("stadium_id", "INT", pk=True, auto_increment=True),
                _col("stadium_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("capacity", "INT", not_null=True),
            ]),
            _table("matches", [
                _col("match_id", "INT", pk=True, auto_increment=True),
                _col("team_id", "INT", not_null=True),
                _col("stadium_id", "INT", not_null=True),
                _col("match_date", "DATE", not_null=True),
                _col("ticket_price", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("team_id", "teams", "team_id"),
                _fk("stadium_id", "stadiums", "stadium_id"),
            ]),
        ],
        "dummy_table": _table("match_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "podcast": {
        "display_name": "Podcast Network",
        "main_tables": [
            _table("networks", [
                _col("network_id", "INT", pk=True, auto_increment=True),
                _col("network_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("launch_year", "SMALLINT"),
            ]),
            _table("shows", [
                _col("show_id", "INT", pk=True, auto_increment=True),
                _col("network_id", "INT", not_null=True),
                _col("show_title", "VARCHAR(120)", not_null=True),
                _col("rating", "DECIMAL(3,1)"),
            ], [_fk("network_id", "networks", "network_id")]),
            _table("hosts", [
                _col("host_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("episodes", [
                _col("episode_id", "INT", pk=True, auto_increment=True),
                _col("show_id", "INT", not_null=True),
                _col("host_id", "INT", not_null=True),
                _col("episode_title", "VARCHAR(120)", not_null=True),
                _col("release_date", "DATE", not_null=True),
                _col("duration_min", "INT", not_null=True),
            ], [
                _fk("show_id", "shows", "show_id"),
                _fk("host_id", "hosts", "host_id"),
            ]),
        ],
        "dummy_table": _table("audio_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "coworking": {
        "display_name": "Coworking Space",
        "main_tables": [
            _table("hubs", [
                _col("hub_id", "INT", pk=True, auto_increment=True),
                _col("hub_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("total_desks", "INT", not_null=True),
            ]),
            _table("desks", [
                _col("desk_id", "INT", pk=True, auto_increment=True),
                _col("hub_id", "INT", not_null=True),
                _col("desk_code", "VARCHAR(20)", not_null=True),
                _col("hourly_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("hub_id", "hubs", "hub_id")]),
            _table("cowork_members", [
                _col("member_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("company", "VARCHAR(100)"),
            ]),
            _table("desk_bookings", [
                _col("booking_id", "INT", pk=True, auto_increment=True),
                _col("desk_id", "INT", not_null=True),
                _col("member_id", "INT", not_null=True),
                _col("booking_date", "DATE", not_null=True),
                _col("total_fee", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("desk_id", "desks", "desk_id"),
                _fk("member_id", "cowork_members", "member_id"),
            ]),
        ],
        "dummy_table": _table("hub_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "bakery": {
        "display_name": "Bakery Management",
        "main_tables": [
            _table("bakeries", [
                _col("bakery_id", "INT", pk=True, auto_increment=True),
                _col("bakery_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("star_rating", "TINYINT"),
            ]),
            _table("pastries", [
                _col("pastry_id", "INT", pk=True, auto_increment=True),
                _col("bakery_id", "INT", not_null=True),
                _col("pastry_name", "VARCHAR(100)", not_null=True),
                _col("price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("bakery_id", "bakeries", "bakery_id")]),
            _table("bakery_customers", [
                _col("customer_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("bakery_orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("pastry_id", "INT", not_null=True),
                _col("customer_id", "INT", not_null=True),
                _col("order_date", "DATE", not_null=True),
                _col("quantity", "INT", not_null=True),
                _col("total_amount", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("pastry_id", "pastries", "pastry_id"),
                _fk("customer_id", "bakery_customers", "customer_id"),
            ]),
        ],
        "dummy_table": _table("recipe_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "auto_repair": {
        "display_name": "Auto Repair Shop",
        "main_tables": [
            _table("garages", [
                _col("garage_id", "INT", pk=True, auto_increment=True),
                _col("garage_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("bays_count", "INT", not_null=True),
            ]),
            _table("mechanics", [
                _col("mechanic_id", "INT", pk=True, auto_increment=True),
                _col("garage_id", "INT", not_null=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("hourly_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("garage_id", "garages", "garage_id")]),
            _table("vehicles", [
                _col("vehicle_id", "INT", pk=True, auto_increment=True),
                _col("plate_number", "VARCHAR(20)", not_null=True, unique=True),
                _col("model_name", "VARCHAR(80)", not_null=True),
                _col("model_year", "SMALLINT"),
            ]),
            _table("repair_jobs", [
                _col("job_id", "INT", pk=True, auto_increment=True),
                _col("mechanic_id", "INT", not_null=True),
                _col("vehicle_id", "INT", not_null=True),
                _col("job_date", "DATE", not_null=True),
                _col("repair_cost", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("mechanic_id", "mechanics", "mechanic_id"),
                _fk("vehicle_id", "vehicles", "vehicle_id"),
            ]),
        ],
        "dummy_table": _table("shop_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "salon": {
        "display_name": "Salon & Spa",
        "main_tables": [
            _table("salons", [
                _col("salon_id", "INT", pk=True, auto_increment=True),
                _col("salon_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("star_rating", "TINYINT"),
            ]),
            _table("stylists", [
                _col("stylist_id", "INT", pk=True, auto_increment=True),
                _col("salon_id", "INT", not_null=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("service_fee", "DECIMAL(8,2)", not_null=True),
            ], [_fk("salon_id", "salons", "salon_id")]),
            _table("salon_clients", [
                _col("client_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("appointments", [
                _col("appointment_id", "INT", pk=True, auto_increment=True),
                _col("stylist_id", "INT", not_null=True),
                _col("client_id", "INT", not_null=True),
                _col("appt_date", "DATE", not_null=True),
                _col("amount", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("stylist_id", "stylists", "stylist_id"),
                _fk("client_id", "salon_clients", "client_id"),
            ]),
        ],
        "dummy_table": _table("salon_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "railway": {
        "display_name": "Railway Reservation",
        "main_tables": [
            _table("rail_zones", [
                _col("zone_id", "INT", pk=True, auto_increment=True),
                _col("zone_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("station_count", "INT", not_null=True),
            ]),
            _table("trains", [
                _col("train_id", "INT", pk=True, auto_increment=True),
                _col("zone_id", "INT", not_null=True),
                _col("train_name", "VARCHAR(100)", not_null=True),
                _col("fare", "DECIMAL(8,2)", not_null=True),
            ], [_fk("zone_id", "rail_zones", "zone_id")]),
            _table("passengers", [
                _col("passenger_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("rail_tickets", [
                _col("ticket_id", "INT", pk=True, auto_increment=True),
                _col("train_id", "INT", not_null=True),
                _col("passenger_id", "INT", not_null=True),
                _col("travel_date", "DATE", not_null=True),
                _col("ticket_price", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("train_id", "trains", "train_id"),
                _fk("passenger_id", "passengers", "passenger_id"),
            ]),
        ],
        "dummy_table": _table("rail_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "weather": {
        "display_name": "Weather Monitoring",
        "main_tables": [
            _table("regions", [
                _col("region_id", "INT", pk=True, auto_increment=True),
                _col("region_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(80)", not_null=True),
                _col("station_count", "INT", not_null=True),
            ]),
            _table("weather_stations", [
                _col("station_id", "INT", pk=True, auto_increment=True),
                _col("region_id", "INT", not_null=True),
                _col("station_name", "VARCHAR(100)", not_null=True),
                _col("altitude_m", "INT", not_null=True),
            ], [_fk("region_id", "regions", "region_id")]),
            _table("sensors", [
                _col("sensor_id", "INT", pk=True, auto_increment=True),
                _col("sensor_name", "VARCHAR(100)", not_null=True),
                _col("sensor_type", "VARCHAR(60)", not_null=True),
                _col("accuracy_pct", "DECIMAL(5,2)"),
            ]),
            _table("readings", [
                _col("reading_id", "INT", pk=True, auto_increment=True),
                _col("station_id", "INT", not_null=True),
                _col("sensor_id", "INT", not_null=True),
                _col("recorded_on", "DATE", not_null=True),
                _col("temperature", "DECIMAL(5,2)", not_null=True),
            ], [
                _fk("station_id", "weather_stations", "station_id"),
                _fk("sensor_id", "sensors", "sensor_id"),
            ]),
        ],
        "dummy_table": _table("weather_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "gaming": {
        "display_name": "Esports & Gaming",
        "main_tables": [
            _table("tournaments", [
                _col("tournament_id", "INT", pk=True, auto_increment=True),
                _col("tournament_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("prize_pool", "DECIMAL(10,2)", not_null=True),
            ]),
            _table("clans", [
                _col("clan_id", "INT", pk=True, auto_increment=True),
                _col("tournament_id", "INT", not_null=True),
                _col("clan_name", "VARCHAR(100)", not_null=True),
                _col("rank_score", "INT", not_null=True),
            ], [_fk("tournament_id", "tournaments", "tournament_id")]),
            _table("players", [
                _col("player_id", "INT", pk=True, auto_increment=True),
                _col("gamertag", "VARCHAR(80)", not_null=True, unique=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("level", "TINYINT"),
            ]),
            _table("game_results", [
                _col("result_id", "INT", pk=True, auto_increment=True),
                _col("clan_id", "INT", not_null=True),
                _col("player_id", "INT", not_null=True),
                _col("played_on", "DATE", not_null=True),
                _col("score", "INT", not_null=True),
            ], [
                _fk("clan_id", "clans", "clan_id"),
                _fk("player_id", "players", "player_id"),
            ]),
        ],
        "dummy_table": _table("match_logs", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "charity": {
        "display_name": "Charity & Donations",
        "main_tables": [
            _table("charities", [
                _col("charity_id", "INT", pk=True, auto_increment=True),
                _col("charity_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("founded_year", "SMALLINT"),
            ]),
            _table("campaigns", [
                _col("campaign_id", "INT", pk=True, auto_increment=True),
                _col("charity_id", "INT", not_null=True),
                _col("campaign_name", "VARCHAR(120)", not_null=True),
                _col("goal_amount", "DECIMAL(10,2)", not_null=True),
            ], [_fk("charity_id", "charities", "charity_id")]),
            _table("donors", [
                _col("donor_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("donations", [
                _col("donation_id", "INT", pk=True, auto_increment=True),
                _col("campaign_id", "INT", not_null=True),
                _col("donor_id", "INT", not_null=True),
                _col("donated_on", "DATE", not_null=True),
                _col("amount", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("campaign_id", "campaigns", "campaign_id"),
                _fk("donor_id", "donors", "donor_id"),
            ]),
        ],
        "dummy_table": _table("charity_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "law_firm": {
        "display_name": "Law Firm Cases",
        "main_tables": [
            _table("firms", [
                _col("firm_id", "INT", pk=True, auto_increment=True),
                _col("firm_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("founded_year", "SMALLINT"),
            ]),
            _table("attorneys", [
                _col("attorney_id", "INT", pk=True, auto_increment=True),
                _col("firm_id", "INT", not_null=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("hourly_rate", "DECIMAL(8,2)", not_null=True),
            ], [_fk("firm_id", "firms", "firm_id")]),
            _table("legal_clients", [
                _col("client_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("cases", [
                _col("case_id", "INT", pk=True, auto_increment=True),
                _col("attorney_id", "INT", not_null=True),
                _col("client_id", "INT", not_null=True),
                _col("filed_on", "DATE", not_null=True),
                _col("billing_total", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("attorney_id", "attorneys", "attorney_id"),
                _fk("client_id", "legal_clients", "client_id"),
            ]),
        ],
        "dummy_table": _table("case_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "dental": {
        "display_name": "Dental Clinic",
        "main_tables": [
            _table("clinics", [
                _col("clinic_id", "INT", pk=True, auto_increment=True),
                _col("clinic_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("room_count", "INT", not_null=True),
            ]),
            _table("dentists", [
                _col("dentist_id", "INT", pk=True, auto_increment=True),
                _col("clinic_id", "INT", not_null=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("consult_fee", "DECIMAL(8,2)", not_null=True),
            ], [_fk("clinic_id", "clinics", "clinic_id")]),
            _table("dental_patients", [
                _col("patient_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("treatments", [
                _col("treatment_id", "INT", pk=True, auto_increment=True),
                _col("dentist_id", "INT", not_null=True),
                _col("patient_id", "INT", not_null=True),
                _col("visit_date", "DATE", not_null=True),
                _col("cost", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("dentist_id", "dentists", "dentist_id"),
                _fk("patient_id", "dental_patients", "patient_id"),
            ]),
        ],
        "dummy_table": _table("dental_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "laundry": {
        "display_name": "Laundry Service",
        "main_tables": [
            _table("branches", [
                _col("branch_id", "INT", pk=True, auto_increment=True),
                _col("branch_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("machine_count", "INT", not_null=True),
            ]),
            _table("services", [
                _col("service_id", "INT", pk=True, auto_increment=True),
                _col("branch_id", "INT", not_null=True),
                _col("service_name", "VARCHAR(100)", not_null=True),
                _col("price_per_kg", "DECIMAL(6,2)", not_null=True),
            ], [_fk("branch_id", "branches", "branch_id")]),
            _table("laundry_customers", [
                _col("customer_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("laundry_orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("service_id", "INT", not_null=True),
                _col("customer_id", "INT", not_null=True),
                _col("drop_date", "DATE", not_null=True),
                _col("bill_amount", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("service_id", "services", "service_id"),
                _fk("customer_id", "laundry_customers", "customer_id"),
            ]),
        ],
        "dummy_table": _table("wash_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "aquarium": {
        "display_name": "Aquarium Exhibits",
        "main_tables": [
            _table("aquariums", [
                _col("aquarium_id", "INT", pk=True, auto_increment=True),
                _col("aquarium_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("tank_count", "INT", not_null=True),
            ]),
            _table("tanks", [
                _col("tank_id", "INT", pk=True, auto_increment=True),
                _col("aquarium_id", "INT", not_null=True),
                _col("tank_name", "VARCHAR(100)", not_null=True),
                _col("volume_liters", "INT", not_null=True),
            ], [_fk("aquarium_id", "aquariums", "aquarium_id")]),
            _table("visitors", [
                _col("visitor_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("passes", [
                _col("pass_id", "INT", pk=True, auto_increment=True),
                _col("tank_id", "INT", not_null=True),
                _col("visitor_id", "INT", not_null=True),
                _col("visit_date", "DATE", not_null=True),
                _col("price", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("tank_id", "tanks", "tank_id"),
                _fk("visitor_id", "visitors", "visitor_id"),
            ]),
        ],
        "dummy_table": _table("tank_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "solar": {
        "display_name": "Solar Energy Grid",
        "main_tables": [
            _table("solar_plants", [
                _col("plant_id", "INT", pk=True, auto_increment=True),
                _col("plant_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("capacity_mw", "INT", not_null=True),
            ]),
            _table("inverters", [
                _col("inverter_id", "INT", pk=True, auto_increment=True),
                _col("plant_id", "INT", not_null=True),
                _col("model_code", "VARCHAR(40)", not_null=True),
                _col("output_kw", "DECIMAL(8,2)", not_null=True),
            ], [_fk("plant_id", "solar_plants", "plant_id")]),
            _table("grid_buyers", [
                _col("buyer_id", "INT", pk=True, auto_increment=True),
                _col("buyer_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("energy_sales", [
                _col("sale_id", "INT", pk=True, auto_increment=True),
                _col("inverter_id", "INT", not_null=True),
                _col("buyer_id", "INT", not_null=True),
                _col("sale_date", "DATE", not_null=True),
                _col("revenue", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("inverter_id", "inverters", "inverter_id"),
                _fk("buyer_id", "grid_buyers", "buyer_id"),
            ]),
        ],
        "dummy_table": _table("grid_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "florist": {
        "display_name": "Florist Shop",
        "main_tables": [
            _table("flower_shops", [
                _col("shop_id", "INT", pk=True, auto_increment=True),
                _col("shop_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("rating", "DECIMAL(3,1)"),
            ]),
            _table("bouquets", [
                _col("bouquet_id", "INT", pk=True, auto_increment=True),
                _col("shop_id", "INT", not_null=True),
                _col("bouquet_name", "VARCHAR(100)", not_null=True),
                _col("price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("shop_id", "flower_shops", "shop_id")]),
            _table("buyers", [
                _col("buyer_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("floral_orders", [
                _col("order_id", "INT", pk=True, auto_increment=True),
                _col("bouquet_id", "INT", not_null=True),
                _col("buyer_id", "INT", not_null=True),
                _col("order_date", "DATE", not_null=True),
                _col("total_cost", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("bouquet_id", "bouquets", "bouquet_id"),
                _fk("buyer_id", "buyers", "buyer_id"),
            ]),
        ],
        "dummy_table": _table("petal_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "coding_bootcamp": {
        "display_name": "Coding Bootcamp",
        "main_tables": [
            _table("campuses", [
                _col("campus_id", "INT", pk=True, auto_increment=True),
                _col("campus_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("seats", "INT", not_null=True),
            ]),
            _table("cohorts", [
                _col("cohort_id", "INT", pk=True, auto_increment=True),
                _col("campus_id", "INT", not_null=True),
                _col("cohort_name", "VARCHAR(100)", not_null=True),
                _col("tuition_fee", "DECIMAL(10,2)", not_null=True),
            ], [_fk("campus_id", "campuses", "campus_id")]),
            _table("learners", [
                _col("learner_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("bootcamp_enrollments", [
                _col("enrollment_id", "INT", pk=True, auto_increment=True),
                _col("cohort_id", "INT", not_null=True),
                _col("learner_id", "INT", not_null=True),
                _col("enrolled_on", "DATE", not_null=True),
                _col("amount_paid", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("cohort_id", "cohorts", "cohort_id"),
                _fk("learner_id", "learners", "learner_id"),
            ]),
        ],
        "dummy_table": _table("cohort_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "vineyard": {
        "display_name": "Vineyard & Winery",
        "main_tables": [
            _table("estates", [
                _col("estate_id", "INT", pk=True, auto_increment=True),
                _col("estate_name", "VARCHAR(120)", not_null=True),
                _col("region", "VARCHAR(80)", not_null=True),
                _col("acres", "INT", not_null=True),
            ]),
            _table("vintages", [
                _col("vintage_id", "INT", pk=True, auto_increment=True),
                _col("estate_id", "INT", not_null=True),
                _col("wine_name", "VARCHAR(100)", not_null=True),
                _col("bottle_price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("estate_id", "estates", "estate_id")]),
            _table("distributors", [
                _col("distributor_id", "INT", pk=True, auto_increment=True),
                _col("company_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("shipments", [
                _col("shipment_id", "INT", pk=True, auto_increment=True),
                _col("vintage_id", "INT", not_null=True),
                _col("distributor_id", "INT", not_null=True),
                _col("ship_date", "DATE", not_null=True),
                _col("shipment_value", "DECIMAL(10,2)", not_null=True),
            ], [
                _fk("vintage_id", "vintages", "vintage_id"),
                _fk("distributor_id", "distributors", "distributor_id"),
            ]),
        ],
        "dummy_table": _table("cellar_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "astronomy": {
        "display_name": "Astronomy Observatory",
        "main_tables": [
            _table("observatories", [
                _col("observatory_id", "INT", pk=True, auto_increment=True),
                _col("observatory_name", "VARCHAR(120)", not_null=True),
                _col("country", "VARCHAR(80)", not_null=True),
                _col("elevation_m", "INT", not_null=True),
            ]),
            _table("telescopes", [
                _col("telescope_id", "INT", pk=True, auto_increment=True),
                _col("observatory_id", "INT", not_null=True),
                _col("telescope_name", "VARCHAR(100)", not_null=True),
                _col("aperture_cm", "INT", not_null=True),
            ], [_fk("observatory_id", "observatories", "observatory_id")]),
            _table("researchers", [
                _col("researcher_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("city", "VARCHAR(80)"),
            ]),
            _table("observations", [
                _col("observation_id", "INT", pk=True, auto_increment=True),
                _col("telescope_id", "INT", not_null=True),
                _col("researcher_id", "INT", not_null=True),
                _col("observed_on", "DATE", not_null=True),
                _col("exposure_sec", "INT", not_null=True),
            ], [
                _fk("telescope_id", "telescopes", "telescope_id"),
                _fk("researcher_id", "researchers", "researcher_id"),
            ]),
        ],
        "dummy_table": _table("sky_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },

    "food_delivery": {
        "display_name": "Food Delivery Platform",
        "main_tables": [
            _table("kitchens", [
                _col("kitchen_id", "INT", pk=True, auto_increment=True),
                _col("kitchen_name", "VARCHAR(120)", not_null=True),
                _col("city", "VARCHAR(80)", not_null=True),
                _col("star_rating", "TINYINT"),
            ]),
            _table("dishes", [
                _col("dish_id", "INT", pk=True, auto_increment=True),
                _col("kitchen_id", "INT", not_null=True),
                _col("dish_name", "VARCHAR(100)", not_null=True),
                _col("price", "DECIMAL(8,2)", not_null=True),
            ], [_fk("kitchen_id", "kitchens", "kitchen_id")]),
            _table("diners", [
                _col("diner_id", "INT", pk=True, auto_increment=True),
                _col("full_name", "VARCHAR(100)", not_null=True),
                _col("email", "VARCHAR(120)", not_null=True, unique=True),
                _col("phone", "VARCHAR(20)"),
            ]),
            _table("deliveries", [
                _col("delivery_id", "INT", pk=True, auto_increment=True),
                _col("dish_id", "INT", not_null=True),
                _col("diner_id", "INT", not_null=True),
                _col("ordered_on", "DATE", not_null=True),
                _col("total_amount", "DECIMAL(8,2)", not_null=True),
            ], [
                _fk("dish_id", "dishes", "dish_id"),
                _fk("diner_id", "diners", "diner_id"),
            ]),
        ],
        "dummy_table": _table("delivery_notes", [
            _col("note_id", "INT"),
            _col("note_text", "VARCHAR(200)"),
            _col("noted_on", "DATE"),
        ]),
    },
}


def get_all_tables(domain: dict) -> list[dict]:
    """Return all 5 tables (4 main + dummy) for a domain."""
    return domain["main_tables"] + [domain["dummy_table"]]


def get_insert_order(domain: dict) -> list[dict]:
    """
    Topologically sort tables so parent tables are inserted before children.
    Only considers the 4 main tables plus dummy (dummy has no FKs).
    """
    tables = get_all_tables(domain)
    table_map = {t["name"]: t for t in tables}
    in_degree: dict[str, int] = {t["name"]: 0 for t in tables}
    dependents: dict[str, list[str]] = {t["name"]: [] for t in tables}

    for table in tables:
        for fk in table["foreign_keys"]:
            parent = fk["references_table"]
            if parent in table_map:
                in_degree[table["name"]] += 1
                dependents[parent].append(table["name"])

    queue = [name for name, deg in in_degree.items() if deg == 0]
    ordered_names: list[str] = []

    while queue:
        current = queue.pop(0)
        ordered_names.append(current)
        for child in dependents[current]:
            in_degree[child] -= 1
            if in_degree[child] == 0:
                queue.append(child)

    return [table_map[name] for name in ordered_names]


def get_delete_order(domain: dict) -> list[dict]:
    """Reverse of insert order â€” children deleted before parents."""
    return list(reversed(get_insert_order(domain)))


def get_main_tables(domain: dict) -> list[dict]:
    """Return only the 4 main tables."""
    return domain["main_tables"]


def get_domain_keys() -> list[str]:
    """Return sorted list of all 50 domain keys."""
    return sorted(DOMAIN_SCHEMAS.keys())


assert len(DOMAIN_SCHEMAS) == 50, f"Expected 50 domains, got {len(DOMAIN_SCHEMAS)}"

for _key, _domain in DOMAIN_SCHEMAS.items():
    assert len(_domain["main_tables"]) >= 4, f"Domain {_key} has fewer than 4 main tables"
