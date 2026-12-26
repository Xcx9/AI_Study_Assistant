SELECT
    documents.id,
    documents.filename,
    documents.status,
    document_contents.page_count
FROM documents
LEFT JOIN document_contents
    ON documents.id = document_contents.document_id
ORDER BY documents.uploaded_at DESC;
