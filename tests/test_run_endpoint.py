import unittest
from unittest.mock import patch

from fastapi import HTTPException
from backend.api import main


class RunEndpointTests(unittest.IsolatedAsyncioTestCase):
    async def test_valid_configuration_does_not_invent_an_experiment(self):
        with patch.dict(main.datasets, {'dataset': {'status': 'processed'}}, clear=True), \
             patch.dict(main.algorithms, {'algorithm': {'id': 'algorithm'}}, clear=True), \
             patch.dict(main.runs, {}, clear=True):
            with self.assertRaises(HTTPException) as result:
                await main.create_run({'dataset_id': 'dataset', 'algorithm_id': 'algorithm'})
            self.assertEqual(result.exception.status_code, 501)
            self.assertIn('No benchmark was run', result.exception.detail)
            self.assertEqual(main.runs, {})

    async def test_missing_dataset_is_rejected(self):
        with patch.dict(main.datasets, {}, clear=True):
            with self.assertRaises(HTTPException) as result:
                await main.create_run({'dataset_id': 'missing', 'algorithm_id': 'algorithm'})
            self.assertEqual(result.exception.status_code, 404)

    def test_health_distinguishes_server_and_executor(self):
        self.assertEqual(main.health_check()['status'], 'healthy')
        self.assertEqual(main.health_check()['execution'], 'not_connected')


if __name__ == '__main__':
    unittest.main()
