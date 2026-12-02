import matplotlib.pyplot as plt


def plot_learning_curves(per_type_table, tatsuoka_table):
    figure, axes = plt.subplots(1, 2, figsize=(14, 5))

    for task_type in per_type_table.columns:
        axes[0].plot(per_type_table.index, per_type_table[task_type], label=task_type)
    axes[0].set_xlabel("training step")
    axes[0].set_ylabel("held-out exact match")
    axes[0].set_title("Accuracy per task type")
    axes[0].set_ylim(-0.02, 1.02)
    axes[0].legend(fontsize=6, ncol=2)

    axes[1].plot(tatsuoka_table.index, tatsuoka_table.sum(axis=1), marker="o")
    axes[1].set_xlabel("training step")
    axes[1].set_ylabel("Tatsuoka items solved (of 20)")
    axes[1].set_title("Tatsuoka items solved")
    axes[1].set_ylim(-0.5, 20.5)

    plt.tight_layout()
    plt.show()
