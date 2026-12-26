from app.services.repositories.document_repository import DocumentRepository


def run():
    print("AI Study Assistant started!")
    repository = DocumentRepository()
    for document in repository.list_documents():
        print(document)


if __name__ == "__main__":
    run()
