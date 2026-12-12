# Service AI -- chatbot (assistant a regles + RAG)
# TODO -- a ecrire a la main :
#   - app = Flask + CORS + /metrics ; protege par JWT
#   - answer(message) : reponses a regles (tarifs, deblocage, stations...)
#   - POST /v1/ai/chat : si la regle ne sait pas -> rag.answer(message)
#   - POST /v1/ai/rag : rag.answer + rag.search (passages sources)
#   - GET /health
