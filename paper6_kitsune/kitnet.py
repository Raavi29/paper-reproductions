"""KitNET: many tiny autoencoders that learn what normal traffic looks like.

An autoencoder squeezes its input and tries to rebuild it. Trained on normal
packets only, it rebuilds normal ones well and strange ones badly, so the
rebuilding error (RMSE) works as an alarm level.

1. The first packets decide which features belong together (they move together).
2. Every group of at most `group_size` features gets its own autoencoder.
3. One last autoencoder takes all their errors and gives a single score.

Learning goes packet by packet, as in the paper. After training nothing
changes any more, so all later packets are scored in one go.
"""
import numpy as np
from numba import njit
from scipy.cluster.hierarchy import linkage, to_tree
from scipy.spatial.distance import squareform

RATE = 0.1
SQUEEZE = 0.75  # hidden neurons per input


def feature_groups(x, group_size):
    """Cluster features by correlation, then cut until every group is small enough."""
    # Running means, as in the authors' code, so the grouping comes out the same.
    off = x - np.cumsum(x, axis=0) / np.arange(1, len(x) + 1)[:, None]
    size = np.sqrt((off**2).sum(axis=0))
    norm = np.outer(size, size)
    norm[norm == 0] = 1e-100
    distance = np.maximum(1 - off.T @ off / norm, 0)
    np.fill_diagonal(distance, 0)
    tree = to_tree(linkage(squareform((distance + distance.T) / 2, checks=False)))

    def cut(node):
        if node.count <= group_size:
            return [np.array(node.pre_order())]
        return cut(node.get_left()) + cut(node.get_right())

    return cut(tree)


@njit(cache=True)
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


@njit(cache=True)
def train_autoencoder(x, weights):
    """Learn from the rows one by one. Returns the model and the error on each row."""
    low, high = np.full(x.shape[1], np.inf), np.full(x.shape[1], -np.inf)
    to_hidden, to_output = np.zeros(weights.shape[1]), np.zeros(weights.shape[0])
    errors = np.empty(len(x))
    for i in range(len(x)):
        low, high = np.minimum(low, x[i]), np.maximum(high, x[i])
        row = (x[i] - low) / (high - low + 1e-16)
        hidden = sigmoid(row @ weights + to_hidden)
        wrong = row - sigmoid(weights @ hidden + to_output)
        back = (wrong @ weights) * hidden * (1 - hidden)
        weights += RATE * (np.outer(row, back) + np.outer(wrong, hidden))
        to_hidden += RATE * back
        to_output += RATE * wrong
        errors[i] = np.sqrt(np.mean(wrong**2))
    return (weights, to_hidden, to_output, low, high), errors


def rebuild_error(model, x):
    weights, to_hidden, to_output, low, high = model
    row = (x - low) / (high - low + 1e-16)
    hidden = sigmoid(row @ weights + to_hidden)
    return np.sqrt(((row - sigmoid(hidden @ weights.T + to_output)) ** 2).mean(axis=1))


def start_weights(inputs):
    hidden = int(np.ceil(inputs * SQUEEZE))
    return np.random.RandomState(1234).uniform(-1 / inputs, 1 / inputs, (inputs, hidden))


def fit(x_groups, x_train, group_size=10):
    groups = feature_groups(x_groups, group_size)
    models, errors = [], []
    for g in groups:
        model, error = train_autoencoder(np.ascontiguousarray(x_train[:, g]), start_weights(len(g)))
        models.append(model)
        errors.append(error)
    last, _ = train_autoencoder(np.ascontiguousarray(np.array(errors).T), start_weights(len(groups)))
    return groups, models, last


def score(kitnet, x):
    groups, models, last = kitnet
    errors = np.array([rebuild_error(m, x[:, g]) for g, m in zip(groups, models)]).T
    return rebuild_error(last, errors)
