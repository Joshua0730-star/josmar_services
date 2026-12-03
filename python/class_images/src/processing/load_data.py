from matplotlib.pyplot import cla
import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from pathlib import Path


        


### definir transformaciones (normalizamos valores de 0-255 a una escala de 0-1 y converimos a tensor)

transform = transforms.Compose([transforms.Grayscale(num_output_channels=1), transforms.Resize((28,28)), transforms.ToTensor()]) ### <-- luego podriamos aplicar normalize() para hacer una normalizacion de los datos

### Grayscale: para pasar las imagenes a escala de grises
### Resize: para convertirla a dimension 28*28

def load_dataset(batch_size: int = 32, seed: int = 42):

    ### guardar los datos en la carpeta adecuada

    data_dir = Path(__file__).resolve().parents[2] / "data"
    
    train_data = datasets.FashionMNIST(root=data_dir, download=True, transform=transform)
    test_data = datasets.FashionMNIST(root=data_dir,download=True, train=False, transform=transform)


    
    
    ### clases
    class_names = train_data.classes    
    print(class_names)

    ## crear los dataloaders con (batch size,y semilla)

    generator = torch.Generator()
    generator.manual_seed(seed)
    

    train_loader = DataLoader(
        train_data,
        batch_size=batch_size,
        shuffle=True, ## <-- para mezclar los datos en un orden aleatorio
        num_workers=0,
        generator=generator
        )

    test_loader = DataLoader(
        test_data,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
        generator=generator
        )

    


    return train_loader, test_loader, class_names
    


    ###

    # img= img.detach().cpu().numpy()
    # img_to_show = img.squeeze() ### para adecuar al formato de pyplot, eliminado el canal y dejando solo w y h.
    # plt.figure(figsize=(4, 4))
    # plt.imshow(img_to_show, cmap="gray")
    # plt.title(f"Clase:  {class_names[label]}")
    # plt.axis("off") ### <-- ocultar ejes numericos
    # plt.show()
    

    



    
   

