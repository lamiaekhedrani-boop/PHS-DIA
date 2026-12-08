from unittest import TestCase

from app.modules.ml.pipeline import COLUMNS, fit, parse_csv, synthetic_csv


class PipelineTests(TestCase):
    def test_synthetic_dataset_fits_and_measures_isolation_forest(self):
        samples = parse_csv(synthetic_csv())
        model, train, test = fit(samples)
        self.assertEqual(len(samples), 200)
        self.assertEqual(model.n_features_in_, len(COLUMNS) - 1)
        self.assertTrue(0 <= train <= 1)
        self.assertTrue(0 <= test <= 1)
        self.assertEqual(model.predict([[15, 43, 2, 1]]).shape, (1,))

    def test_rejects_csv_with_personal_columns_or_missing_class(self):
        with self.assertRaises(ValueError):
            parse_csv("nom,is_anomaly\nAlice,0\n")
        with self.assertRaises(ValueError):
            parse_csv(synthetic_csv().splitlines()[0] + "\n0,2,12,0,0\n")
