# AI Ethics Compliance Agent
# Built by Trisha J

from agent.graph import build_graph

def main():
    print("="*60)
    print("🤖 AI Ethics Compliance Agent")
    print("="*60)
    
    # Get product description from user
    print("\nDescribe the AI product you want to review:")
    product_description = input("> ").strip()
    
    if not product_description:
        print("❌ No description provided. Exiting.")
        return
    
    # Build and run the graph
    graph = build_graph()
    
    # Initial state
    initial_state = {
        "product_description": product_description,
        "retrieved_frameworks": [],
        "review_findings": "",
        "quality_score": 0,
        "retry_count": 0,
        "human_approved": False,
        "final_report": ""
    }
    
    print("\n🚀 Starting compliance review...\n")
    
    # Run the graph
    result = graph.invoke(initial_state)
    
    print("\n✅ Review complete!")

if __name__ == "__main__":
    main()