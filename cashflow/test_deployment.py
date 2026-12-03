from unittest.mock import patch
from django.db import DatabaseError
from django.test import TestCase


class DeploymentHealthTests(TestCase):
    def test_readiness_checks_database_and_cannot_be_cached(self):
        response = self.client.get('/health/ready/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ready'})
        self.assertIn('no-store', response['Cache-Control'])

    def test_database_error_is_not_disclosed(self):
        with patch('config.health.connection.cursor', side_effect=DatabaseError('private database detail')):
            response = self.client.get('/health/ready/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'unavailable'})
        self.assertNotIn(b'private database detail', response.content)
        self.assertEqual(self.client.get('/health/live/').status_code, 200)

    def test_health_routes_are_read_only(self):
        self.assertEqual(self.client.post('/health/live/').status_code, 405)
        self.assertEqual(self.client.post('/health/ready/').status_code, 405)
