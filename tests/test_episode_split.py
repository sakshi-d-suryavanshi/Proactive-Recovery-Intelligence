import numpy as np
import pytest

from backend.predictor.models import split_episode_indices


def test_episode_split_keeps_each_episode_in_one_partition():
    episode_ids = np.array(
        ["episode-a"] * 4 + ["episode-b"] * 3 + ["episode-c"] * 5
    )

    train, test = split_episode_indices(
        episode_ids, test_size=0.33, random_state=42
    )

    train_episodes = set(episode_ids[train])
    test_episodes = set(episode_ids[test])

    assert train_episodes
    assert test_episodes
    assert train_episodes.isdisjoint(test_episodes)
    assert sorted(np.concatenate([train, test]).tolist()) == list(
        range(len(episode_ids))
    )


def test_episode_split_is_reproducible():
    episode_ids = ["a", "a", "b", "b", "c", "c", "d", "d"]

    first = split_episode_indices(episode_ids, random_state=42)
    second = split_episode_indices(episode_ids, random_state=42)

    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])


@pytest.mark.parametrize(
    "episode_ids",
    [[], ["only-one"], ["a", "a"], ["a", None, "b"]],
)
def test_episode_split_rejects_invalid_episode_groups(episode_ids):
    with pytest.raises(ValueError):
        split_episode_indices(episode_ids)


def test_episode_split_rejects_invalid_test_size():
    with pytest.raises(ValueError):
        split_episode_indices(["a", "b"], test_size=1.0)
