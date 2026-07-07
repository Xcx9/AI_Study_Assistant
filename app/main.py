from app.services import upload_service
from services.upload_service import UploadService
from services.repositories import document_repository


def run():
    print("AI Study Assistant started!")
    repository = document_repository.DocumentRepository()
    upload_service = UploadService(repository)
    upload_service.upload("Algorithm.pdf")
    upload_service.upload("Gobelen.pdf")
    print(repository.get_all())



if __name__ == '__main__':
    run()
