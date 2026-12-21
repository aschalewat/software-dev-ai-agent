# Mermaid ER example

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_LINE : contains
    PRODUCT ||--o{ ORDER_LINE : "is ordered in"
    CUSTOMER {
        uuid id PK
        string email UK "not null"
        string full_name
        timestamptz created_at
    }
    ORDER {
        uuid id PK
        uuid customer_id FK
        string status "CHECK in (NEW,PAID,SHIPPED,CANCELLED)"
        numeric total_amount
    }
    ORDER_LINE {
        uuid id PK
        uuid order_id FK
        uuid product_id FK
        int quantity "CHECK > 0"
    }
    PRODUCT {
        uuid id PK
        string sku UK
        numeric unit_price
    }
```

Cardinality tokens: `||` exactly one, `|o` zero or one, `}o` zero or many, `}|` one or many.
