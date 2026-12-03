import torch
import random
import numpy as np


from .model import ImagesModel




def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


### funcion de entrenamiento

def train_model(model: ImagesModel, train_data, loss_function, optimizer, epochs, device):

    history = []

    ## loop 

    for epoch in range(epochs):
        ### modo entrenamiento para el modelo 
        model.train()
        total_loss = 0.0

        ## lotes (batches)

        for images, labels in train_data:
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()

            logits = model(images)
            loss = loss_function(logits, labels)

            ### retropropagacion

            loss.backward()
            optimizer.step()


            total_loss += loss.item() * images.size(0)

        epoch_loss = total_loss / len(train_data.dataset)

        history.append(epoch_loss)


        print(f"Epoca {epoch + 1}/{epochs} | loss: {epoch_loss:.4f}")
    return history



def evaluate_model(model, test_data, loss_function, device, max_examples: int = 15):
    model.eval() ## <-- nos aseguramos de que estemos en modo evaluacion (ya no calcularemos gradientes ni ajustaremos pesos)


    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    
    examples = [] ## guardaremos primeras 15 predicciones para evaluar el modelo graficamente

    with torch.inference_mode():
        for images, labels in test_data:

            images = images.to(device)
            labels = labels.to(device)

            logits = model(images)
            loss = loss_function(logits, labels)

            proba = torch.softmax(logits, dim=1) ### lista de probabilidades segun las 10 clases ubicadas en la dim 1, para que den 1.0

            confidence, predictions = proba.max(dim=1) ## buscamos la clase con mayor puntuaacion y la retornamos

            total_loss += loss.item() * images.size(0) ### <-- loss.item() extrae el valor de perdida, images.size(0) 
            total_correct += (predictions == labels).sum().item()
            total_samples += images.size(0)

             # Guarda solo los primeros ejemplos para la gráfica
            for i in range(images.size(0)):
                if len(examples) >= max_examples:
                    break

                examples.append((
                    images[i].detach().cpu(),
                    labels[i].item(),
                    predictions[i].item(),
                    confidence[i].item(),
                ))

    average_loss = total_loss / total_samples
    accuracy = total_correct / total_samples

    return average_loss, accuracy, examples
    