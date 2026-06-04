"""
Step 2: Convert menu data → Vertex AI embeddings → store in ChromaDB.
Run ONCE after generating menu data.

Usage: python ingest_data.py
"""

import os
import json
from utils.embeddings import MenuVectorStore


def main():
    # Check menu data exists
    if not os.path.exists("data/menu_data.json"):
        print("❌ Menu data not found! Run 'python generate_menu_data.py' first.")
        return

    print("=" * 60)
    print("🔄 Starting Vector DB Ingestion Pipeline")
    print("   Using: Vertex AI Embeddings (text-embedding-004)")
    print("   Target: ChromaDB (local persistent)")
    print("=" * 60)

    # Step 1: Load menu data stats
    with open("data/menu_data.json", "r") as f:
        menu_items = json.load(f)
    print(f"\n📄 Menu data loaded: {len(menu_items)} items")

    # Step 2: Initialize Vector Store + Ingest
    print("\n🔄 Creating embeddings via Vertex AI + storing in ChromaDB...")
    vector_store = MenuVectorStore()
    count = vector_store.ingest_menu_data()

    # Step 3: Verify
    total_in_db = vector_store.get_count()
    print(f"\n✅ ChromaDB now has: {total_in_db} items")

    # Step 4: Test query
    print("\n" + "=" * 60)
    print("🧪 Test Query: 'vegetarian dishes under 300'")
    print("=" * 60)

    results = vector_store.query("vegetarian dishes under 300", top_k=3)

    if results:
        print(f"\n✅ Found {len(results)} results:\n")
        for i, r in enumerate(results, 1):
            meta = r["metadata"]
            print(f"  {i}. {meta['dish_name']} @ {meta['restaurant']}")
            print(f"     Price: ₹{meta['price']} | Similarity: {r['similarity']}")
            print(f"     Dietary: {meta['dietary_tags']}")
            print(f"     Allergens: {meta['allergens']}")
            print()
    else:
        print("⚠️ No results found. Check similarity threshold.")

    print("=" * 60)
    print("✅ INGESTION COMPLETE!")
    print("✅ Now run: streamlit run app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()