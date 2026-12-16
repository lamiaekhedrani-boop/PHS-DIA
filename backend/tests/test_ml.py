from unittest import TestCase

from app.modules.ml.pipeline import COLUMNS, fit, parse_csv, synthetic_csv


class PipelineTests(TestCase):
    def test_synthetic_dataset_fits_and_measures_isolation_forest(self):
        samples = parse_csv(synthetic_csv())
        model, train, test = fit(samples)
        self.assertEqual(len(samples), 800)
        self.assertEqual(model.n_features_in_, len(COLUMNS) - 1)
        self.assertTrue(0 <= train <= 1)
        self.assertTrue(0 <= test <= 1)
        self.assertEqual(model.predict([[15, 43, 2, 1]]).shape, (1,))

    def test_rejects_csv_with_personal_columns_or_missing_class(self):
        with self.assertRaises(ValueError):
            parse_csv("nom,is_anomaly\nAlice,0\n")
        with self.assertRaises(ValueError):
            parse_csv(synthetic_csv().splitlines()[0] + "\n0,2,12,0,0\n")

    def test_partition_has_no_duplicate_vectors_and_fit_ignores_labels(self):
        from app.modules.ml.pipeline import CURRENT, estimator, internal_split
        from app.modules.ml.synthetic import generate

        rows = generate()
        train, test = internal_split(rows)
        self.assertFalse({row[:-1] for row in train} & {row[:-1] for row in test})
        relabelled = tuple((*row[:-1], 1 - row[-1]) for row in rows)
        probe = [[0, 2, 12, 0], [15, 43, 2, 1]]
        first = estimator(rows, CURRENT).score_samples(probe)
        second = estimator(relabelled, CURRENT).score_samples(probe)
        self.assertEqual(first.tolist(), second.tolist())

    def test_comparison_uses_same_benchmark_and_blocks_its_import(self):
        from app.modules.ml.pipeline import CURRENT, comparison, estimator, fingerprint, validate_independence
        from app.modules.ml.synthetic import benchmark, final_holdout, generate

        panel = benchmark()
        self.assertEqual(fingerprint(panel), "16acd2e0aa363e45d17804359516414d9f355946a1f84b79eca8f741f1f53356")
        self.assertEqual(fingerprint(final_holdout()), "b6cb3d72f6c65a970d74da45edc183eadaf8c9b24921de9c6393bf48e2b9e20d")
        with self.assertRaises(ValueError):
            validate_independence(tuple(reversed(panel)))
        with self.assertRaises(ValueError):
            validate_independence(final_holdout())
        model = estimator(generate(), CURRENT)
        result = comparison(model, model)
        self.assertEqual(result["sha256"], fingerprint(panel))
        self.assertEqual(result["candidate"], result["active"])
        self.assertEqual(result["delta"], {name: 0 for name in ("accuracy", "precision", "recall", "f1")})
        self.assertEqual(result["candidate"]["normal"] + result["candidate"]["anomaly"], len(panel))
