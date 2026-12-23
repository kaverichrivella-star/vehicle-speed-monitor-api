import unittest

from src.neural_network import Layer, NeuralNetwork, make_or_demo_network


class NeuralNetworkTests(unittest.TestCase):
    def test_forward_pass_approximates_or_patterns(self) -> None:
        network = make_or_demo_network()

        scores = [network.forward(pattern)[0] for pattern in (
            (0.0, 0.0),
            (1.0, 0.0),
            (0.0, 1.0),
            (1.0, 1.0),
        )]

        self.assertLess(scores[0], 0.5)
        self.assertTrue(all(score >= 0.5 for score in scores[1:]))

    def test_layer_rejects_wrong_input_count(self) -> None:
        layer = Layer(weights=((1.0, 2.0),), biases=(0.0,))

        with self.assertRaisesRegex(ValueError, "Expected 2 inputs"):
            layer.forward((1.0,))

    def test_network_rejects_mismatched_layer_dimensions(self) -> None:
        with self.assertRaisesRegex(ValueError, "dimensions do not match"):
            NeuralNetwork(
                layers=(
                    Layer(weights=((1.0, 2.0),), biases=(0.0,)),
                    Layer(weights=((1.0, 2.0),), biases=(0.0,)),
                )
            )

    def test_network_rejects_non_finite_inputs(self) -> None:
        with self.assertRaisesRegex(ValueError, "finite numbers"):
            make_or_demo_network().forward((float("nan"), 1.0))

    def test_layer_rejects_inconsistent_weight_rows(self) -> None:
        with self.assertRaisesRegex(ValueError, "same non-zero input count"):
            Layer(weights=((1.0,), (1.0, 2.0)), biases=(0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
