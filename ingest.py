# KG pipeline for products.csv columns with extensive logging and error handling
import pandas as pd
import spacy
from py2neo import Graph, Node, Relationship
import logging
import sys
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Step 1: Load CSV
try:
    logging.info("Attempting to load products.csv...")
    df = pd.read_csv("products.csv")
    logging.info(f"Loaded products.csv successfully. Number of rows: {len(df)}")
except FileNotFoundError:
    logging.error("products.csv not found. Please ensure the file exists in the current directory.")
    sys.exit(1)
except Exception as e:
    logging.error(f"Error loading products.csv: {e}")
    traceback.print_exc()
    sys.exit(1)

# Step 2: Initialize spaCy model with error handling for missing model
try:
    logging.info("Loading spaCy model 'en_core_web_sm'...")
    nlp = spacy.load("en_core_web_sm")
    logging.info("spaCy model loaded successfully.")
except OSError:
    logging.warning("Model 'en_core_web_sm' not found. Downloading now...")
    try:
        from spacy.cli import download
        download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")
        logging.info("spaCy model downloaded and loaded successfully.")
    except Exception as e:
        logging.error(f"Failed to download or load spaCy model: {e}")
        traceback.print_exc()
        sys.exit(1)
except Exception as e:
    logging.error(f"Unexpected error loading spaCy model: {e}")
    traceback.print_exc()
    sys.exit(1)

# Step 3: Connect to Neo4j
try:
    logging.info("Connecting to Neo4j database...")
    graph_db = Graph("bolt://localhost:7687", auth=("neo4j","zaY7gIBWIU5fBvBgpT1ZbaTFtQkYumexgNMHSUMotVM"))
    # Test connection
    graph_db.run("RETURN 1")
    logging.info("Connected to Neo4j successfully.")
except Exception as e:
    logging.error(f"Failed to connect to Neo4j: {e}")
    traceback.print_exc()
    sys.exit(1)

for idx, row in df.iterrows():
    try:
        index = row['Index']
        name = row['Name']
        description = row['Description']
        brand = row['Brand']
        category = row['Category']
        price = row['Price']
        currency = row['Currency']
        stock = row['Stock']
        ean = row['EAN']
        color = row['Color']
        size = row['Size']
        availability = row['Availability']
        internal_id = row['Internal ID']

        logging.info(f"Processing product: {name} (EAN: {ean})")

        # Step 4: Extract entities with spaCy
        try:
            doc = nlp(description)
            entities = [(ent.text, ent.label_) for ent in doc.ents]
            logging.info(f"Extracted entities from description: {entities}")
        except Exception as e:
            logging.error(f"spaCy NER failed for product '{name}' (EAN: {ean}): {e}")
            traceback.print_exc()
            entities = []

        # Step 5: Create nodes in KG
        try:
            product_node = Node(
                "Product",
                index=index,
                name=name,
                description=description,
                price=price,
                currency=currency,
                stock=stock,
                ean=ean,
                color=color,
                size=size,
                availability=availability,
                internal_id=internal_id
            )
            graph_db.merge(product_node, "Product", "ean")  # Use EAN as unique key
            logging.info(f"Product node merged for EAN: {ean}")
        except Exception as e:
            logging.error(f"Failed to create/merge Product node for EAN: {ean}: {e}")
            traceback.print_exc()
            continue

        # Brand node
        try:
            brand_node = Node("Brand", name=brand)
            graph_db.merge(brand_node, "Brand", "name")
            logging.info(f"Brand node merged: {brand}")
        except Exception as e:
            logging.error(f"Failed to create/merge Brand node for '{brand}': {e}")
            traceback.print_exc()

        # Category node
        try:
            category_node = Node("Category", name=category)
            graph_db.merge(category_node, "Category", "name")
            logging.info(f"Category node merged: {category}")
        except Exception as e:
            logging.error(f"Failed to create/merge Category node for '{category}': {e}")
            traceback.print_exc()

        # Step 6: Create relationships
        try:
            graph_db.merge(Relationship(product_node, "HAS_BRAND", brand_node))
            logging.info(f"Relationship HAS_BRAND created between Product (EAN: {ean}) and Brand ({brand})")
        except Exception as e:
            logging.error(f"Failed to create HAS_BRAND relationship for EAN: {ean}: {e}")
            traceback.print_exc()

        try:
            graph_db.merge(Relationship(product_node, "BELONGS_TO", category_node))
            logging.info(f"Relationship BELONGS_TO created between Product (EAN: {ean}) and Category ({category})")
        except Exception as e:
            logging.error(f"Failed to create BELONGS_TO relationship for EAN: {ean}: {e}")
            traceback.print_exc()

        # Optional: Create relationships from extracted NER entities
        for ent_text, ent_label in entities:
            if ent_label == "ORG":
                try:
                    org_node = Node("Organization", name=ent_text)
                    graph_db.merge(org_node, "Organization", "name")
                    graph_db.merge(Relationship(product_node, "MENTIONS", org_node))
                    logging.info(f"MENTIONS relationship created: Product (EAN: {ean}) -> Organization ({ent_text})")
                except Exception as e:
                    logging.error(f"Failed to create/merge Organization node or MENTIONS relationship for '{ent_text}': {e}")
                    traceback.print_exc()
    except Exception as e:
        logging.error(f"Unexpected error processing row {idx}: {e}")
        traceback.print_exc()
        continue


