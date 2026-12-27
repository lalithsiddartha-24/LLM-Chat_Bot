import unittest
from unittest.mock import patch

from rag_pipeline import NO_DOCUMENTS_RESPONSE, generate_response


class GenerateResponseTests(unittest.TestCase):
    @patch("rag_pipeline.get_reply")
    @patch("rag_pipeline.query_documents")
    def test_includes_ranked_sources_and_citation_ids(
        self, mock_query_documents, mock_get_reply
    ):
        mock_query_documents.return_value = {
            "documents": [["top result", "next result"]],
            "metadatas": [[{"page_number": 1}, {"page_number": 2}]],
        }
        mock_get_reply.return_value = "answer"

        response = generate_response("question")

        self.assertEqual(response, "answer")
        prompt = mock_get_reply.call_args.args[0][1]["content"]
        self.assertIn("[Source 1]", prompt)
        self.assertIn("top result", prompt)
        self.assertIn("[Source 2]", prompt)
        self.assertIn("next result", prompt)

    @patch("rag_pipeline.get_reply")
    @patch("rag_pipeline.query_documents")
    def test_returns_fallback_when_no_documents_are_found(
        self, mock_query_documents, mock_get_reply
    ):
        mock_query_documents.return_value = {
            "documents": [[]],
            "metadatas": [[]],
        }

        self.assertEqual(generate_response("question"), NO_DOCUMENTS_RESPONSE)
        mock_get_reply.assert_not_called()


if __name__ == "__main__":
    unittest.main()
