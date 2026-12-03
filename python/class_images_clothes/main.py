## orquestar todos los modulos
from pathlib import Path
import torch
from src.training.model import ImagesModel


PROJECT_ROOT = Path(__file__).resolve().parent ### class_images/
CONFIG_PATH = PROJECT_ROOT / "config" / "training" / "01-train.yaml"

model_save_path = PROJECT_ROOT / "models" "fashion_mnist_dense.pth"

# Add parent directory to path for imports


### funcion para leer la config

def get_config(config_path):


    print(f"Iniciando configuracion con {config_path}", flush=True)

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    print(f"Configuracion cargada exitosamente", flush=True)

    ## fijar la semilla
    seed = config["seed"]
    set_seed(seed)

    return config, seed




def main():
    import yaml
    import torch.nn as nn
    import torch.optim as optim
    from src.processing.load_data import load_dataset
    from src.training.train import set_seed, train_model, evaluate_model
    from src.utils.plots import plot_predictions

    ### se obtiene el nombre del archivo de configuracion 1.

    config, seed = get_config(CONFIG_PATH)

    

    

    ### se carga el dataset con los archivos de configuracion 2.

    batch_size = config["data"]["batch_size"]    

    print(f"Cargando dataset...")
    train_data, test_data, class_names = load_dataset(batch_size, seed)


    ### inicializar el modelo



    model = ImagesModel()

    cuda_available = torch.cuda.is_available()

    print(f"Cuda is available: {cuda_available}")

    if cuda_available:
        print(f"CUDA device count: {torch.cuda.device_count()}")
        print(f"CUDA device name: {torch.cuda.get_device_name(0)}")
        device = torch.device('cuda')
        print(f"Using device: CUDA (GPU)")
    else:
        device = torch.device('cpu')
        print(f"Using device: CPU (CUDA not available)")

    


    model = model.to(device)
    


    ### funcion de perdida
    loss_function = nn.CrossEntropyLoss()

    lr = config["training"]["learning_rate"]
    epochs = config["training"]["epochs"]
    ### optimizador
    optimizer = optim.Adam(
        model.parameters(),
        lr=lr
        )

    ### hisotorial

    history = train_model(model, train_data, loss_function, optimizer, epochs, device)


    torch.save(model.state_dict(), model_save_path)

    print(f"Pesos y sesgos guardados en {model_save_path}")

    test_loss, accuracy, examples = evaluate_model(model=model, test_data=test_data, loss_function=loss_function, device=device)

    


    
    print(f"Pérdida en test: {test_loss:.4f}")
    print(f"Exactitud en test: {accuracy:.1%}")

    

    plot_predictions(examples, class_names)



def load_model():
    ## especificamos el dispositivo
    device = torch.device("cpu")

    ## instanciamos la arquitectura establecida en el entrenamiento

    model = ImagesModel(
        ) ## para nuestro experimento 1. lo dejamos con los parametros por defecto


    state_dict = torch.load(model_save_path, map_location=device, weights_only=True) ### cargamos el modelo guardado


    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    return model, device




    

if __name__ == "__main__":
    main()
    

    

    
