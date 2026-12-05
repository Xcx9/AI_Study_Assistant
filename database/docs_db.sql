SELECT filename, status, page_count FROM documents
LEFT JOIN document_contents ON documents.id = document_contents.document_id
ORDER BY documents.uploaded_at DESC;
