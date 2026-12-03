import matplotlib.pyplot as plt

def plot_predictions(examples, class_names):
    fig, axes = plt.subplots(3, 5, figsize=(12, 8))

    for ax, (image, true_id, predicted_id, confidence) in zip(
        axes.flat, examples
    ):
        correct = true_id == predicted_id
        color = "blue" if correct else "red"

        ax.imshow(image.squeeze(), cmap="gray")
        ax.set_title(
            f"Real: {class_names[true_id]}\n"
            f"Predicción: {class_names[predicted_id]} "
            f"({confidence:.1%})",
            color=color,
        )
        ax.axis("off")

    plt.tight_layout()
    plt.show()