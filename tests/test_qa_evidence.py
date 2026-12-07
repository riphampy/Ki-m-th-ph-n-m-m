"""Evidence recording checks; these are not additional coursework test cases."""
import unittest

from qa import playwright_suite


class EvidenceRecordingTests(unittest.TestCase):
    def setUp(self):
        self.case = playwright_suite.ShopUI()
        self.case.checks = []

    def test_records_actual_and_expected_after_success(self):
        with self.case.ui_check('Số lượng', 2, lambda: 2):
            self.case.assertEqual(2, 2)
        self.assertEqual(self.case.checks, [
            {'label': 'Số lượng', 'expected': 2, 'actual': 2, 'result': 'Pass'}])

    def test_failed_assertion_is_recorded_and_propagated(self):
        with self.assertRaises(AssertionError):
            with self.case.ui_check('Số lượng', 2, lambda: 1):
                self.case.assertEqual(1, 2)
        record = self.case.checks[0]
        self.assertEqual((record['actual'], record['expected'], record['result']), (1, 2, 'Fail'))
        self.assertIn('detail', record)

    def test_missing_element_does_not_hide_original_failure(self):
        def missing():
            raise RuntimeError('Element unavailable')

        with self.assertRaisesRegex(AssertionError, 'Original failure'):
            with self.case.ui_check('Nội dung', 'Expected', missing):
                raise AssertionError('Original failure')
        record = self.case.checks[0]
        self.assertIsNone(record['actual'])
        self.assertEqual(record['result'], 'Fail')
        self.assertEqual(record['actual_unavailable'], 'Element unavailable')

    def test_execution_error_is_not_recorded_as_pass(self):
        with self.assertRaisesRegex(RuntimeError, 'Browser closed'):
            with self.case.ui_check('Nội dung', 'Expected', lambda: 'Actual'):
                raise RuntimeError('Browser closed')
        self.assertEqual(self.case.checks[0]['result'], 'Blocked')
