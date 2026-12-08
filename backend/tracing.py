from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()


@tool(description="use this tool to get product price")
def get_product_price(product_name: str):

    prices = { "sugar": 100, "rice": 80, "milk": 120 }

    price = prices.get(product_name.strip().lower())

    if price is None:
        return f"product not found: {product_name}"
    else:
        return f"price of {product_name} is {price}"

agent = create_agent(
    model="openai:gpt-5.5", 
    tools=[get_product_price], 
    system_prompt="you are sales agent for a grocery store, assist public with procusts prices, orders.",
    name="grocery_sales_agent"
)

result = agent.invoke({
    "messages": [ 
        { "role": "user", "content": "5kg sugar price and 2kg apples price" }
     ]
})

print( result )

