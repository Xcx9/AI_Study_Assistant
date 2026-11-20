from app.services.upload_service import UploadService
from app.services.repositories import document_repository


def run():
    print("AI Study Assistant started!")
    repository = document_repository.DocumentRepository()
    upload_service = UploadService(repository)
    for path in file_path:
        upload_service.upload(path)
    for content in repository.get_all_documents_content().values():
        print(content)


if __name__ == '__main__':
    file_path = ["/home/vladimir/PycharmProjects/AI_Study_Assistant/Аналитик данных _ Data Scientist (Стажер _ Junior).pdf",
                 "/home/vladimir/PycharmProjects/AI_Study_Assistant/Кузнецов Владимир Николаевич.pdf",]
    run()
