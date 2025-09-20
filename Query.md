

### **Query Overview**

```cypher
MATCH (c:Category {name: $category})<-[:BELONGS_TO]-(p:Product)-[:HAS_BRAND]->(b:Brand)
OPTIONAL MATCH (p)-[:MENTIONS]->(o:Organization)
WHERE toLower(p.color) = toLower($color)
  AND p.price >= $minPrice
  AND p.price <= $maxPrice
  AND toLower(p.availability) IN ['in_stock', 'limited_stock']
WITH b, 
     count(p) AS productCount,
     collect(DISTINCT o.name) AS MentioningOrganizations,
     collect({
         Name: p.name,
         Description: p.description,
         Price: p.price,
         Currency: p.currency,
         Stock: p.stock,
         EAN: p.ean,
         Color: p.color,
         Size: p.size,
         Availability: p.availability,
         InternalID: p.internal_id
     }) AS Products
ORDER BY productCount DESC
LIMIT 5
RETURN b.name AS Brand,
       productCount AS NumberOfProducts,
       MentioningOrganizations,
       Products AS ProductDetails;
```

---

### **Step-by-Step Explanation**

#### 1️⃣ `MATCH (c:Category {name: $category})<-[:BELONGS_TO]-(p:Product)-[:HAS_BRAND]->(b:Brand)`

* Finds all `Product` nodes linked to a specific `Category` (parameter `$category`).
* Also traverses to the `Brand` of each product.
* Structure:

  ```
  (Category)<-[:BELONGS_TO]-(Product)-[:HAS_BRAND]->(Brand)
  ```
* This forms the **base graph** for our query.

---

#### 2️⃣ `OPTIONAL MATCH (p)-[:MENTIONS]->(o:Organization)`

* Optionally fetches any `Organization` nodes mentioned in the product descriptions (NER extracted).
* `OPTIONAL MATCH` means if a product has no organization mentions, it still gets included — avoids dropping products.

---

#### 3️⃣ `WHERE ...`

Filters products based on:

* **Color**:

  ```cypher
  toLower(p.color) = toLower($color)
  ```

  Case-insensitive match.

* **Price range**:

  ```cypher
  p.price >= $minPrice AND p.price <= $maxPrice
  ```

* **Availability**:

  ```cypher
  toLower(p.availability) IN ['in_stock', 'limited_stock']
  ```

  Only considers products that are actually available.

---

#### 4️⃣ `WITH b, count(p) AS productCount, collect(DISTINCT o.name) AS MentioningOrganizations, collect({...}) AS Products`

* Groups the results **by brand** (`b`).
* Aggregates:

  * `count(p)` → number of products for that brand meeting the criteria.
  * `collect(DISTINCT o.name)` → list of unique organizations mentioning the brand’s products.
  * `collect({...})` → a list of dictionaries containing all **product details** for that brand.

---

#### 5️⃣ `ORDER BY productCount DESC LIMIT 5`

* Sorts the brands **by the number of qualifying products** in descending order.
* Returns only the **top 5 brands**.

---

#### 6️⃣ `RETURN ...`

* `b.name AS Brand` → brand name.
* `productCount AS NumberOfProducts` → number of products for that brand.
* `MentioningOrganizations` → organizations extracted via NER.
* `Products AS ProductDetails` → full list of product attributes.

---

### ✅ **Why this query is powerful / “real-time” ready**

1. Works with **filtered, parameterized inputs** (category, color, price range).
2. Aggregates products by brand dynamically.
3. Includes **NER-based organization mentions** — useful for recommendations or analytics.
4. Returns **structured product details** in a single query — easy for an agent or API.
5. Uses `OPTIONAL MATCH` so it doesn’t fail if data is missing.
6. Limits results to top brands — efficient for real-time queries.

---
