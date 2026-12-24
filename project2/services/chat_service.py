from models.chat_reuqest import ChatRequest
from services.rag_service import get_vector_db
from prompts.chat_prompt import get_chat_prompt

class ChatService:

    def chat(self, chat_data : ChatRequest):

        vector_db = get_vector_db()

        matching_docs = vector_db.similarity_search(query=chat_data.user_msg, k=3)

        rag_data = []

        for doc in matching_docs:
            rag_data.append( doc.page_content )

        ai_prompt = get_chat_prompt(chat_data.user_msg, rag_data)




        return ai_prompt
