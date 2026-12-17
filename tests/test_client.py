import json
import tempfile
import unittest
from pathlib import Path


class ContractTests(unittest.TestCase):
    def test_metadata_schema_is_valid_json_object(self):
        schema = json.loads((Path(__file__).parents[1] / "schemas" / "file_metadata.json").read_text())
        self.assertEqual(schema["type"], "object")
        self.assertIn("needs_review", schema["required"])

    def test_client_requires_an_explicit_configured_model(self):
        import client
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "config.yaml"
            path.write_text("ollama: {base_url: http://127.0.0.1:11434, model: test-model}\ngeneration: {}\n")
            self.assertEqual(client.load_config(path)["ollama"]["model"], "test-model")

    def test_client_rejects_a_placeholder_model(self):
        import client
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "config.yaml"
            path.write_text("ollama: {base_url: http://127.0.0.1:11434, model: REPLACE_WITH_MODEL}\ngeneration: {}\n")
            with self.assertRaises(ValueError):
                client.load_config(path)

    def test_template_uses_the_initial_gemma_model(self):
        import client
        config = client.load_config(Path(__file__).parents[1] / "config.example.yaml")
        self.assertEqual(config["ollama"]["base_url"], "http://192.168.0.214:11434")
        self.assertEqual(config["ollama"]["model"], "gemma4:26b")
        self.assertEqual(config["generation"]["num_ctx"], 4096)
        self.assertEqual(config["generation"]["num_predict"], 512)
        self.assertEqual(config["generation"]["temperature"], 0)
        self.assertEqual(config["generation"]["seed"], 42)


if __name__ == "__main__":
    unittest.main()
