import torch
from io import BytesIO
from PIL import Image, ImageOps
from src.processing.load_data import transform
from src.training.model import ImagesModel



class_names = ["T-shirt/top"
,"Trouser"
,"Pullover"
,"Dress"
,"Coat"
,"Sandal"
,"Shirt"
,"Sneaker"
,"Bag"
,"Ankle boot"]

cuda_is_available = torch.cuda.is_available()

if cuda_is_available:
    device = torch.device("cuda")
else: 
    device = torch.device('cpu')



async def preprocess_image(file, device):
    contents = await file.read() ### <-- buffer
    
    image = Image.open(BytesIO(contents)).convert("L")
    image_inverted = ImageOps.invert(image)
    
    
    image_tensor = transform(image_inverted)
    image_tensor = image_tensor.unsqueeze(0).to(device)

    return image_tensor ### la imagen en el formato adecuado





def forward(model , x):

    ### poner el modelo en modo evaluacion.
    
    model.eval()

    with torch.inference_mode():
        logits = model(x)
        prob = torch.softmax(logits, dim=1)

        confidence, predict_id = prob.max(dim=1)

    class_id = predict_id.item()

    class_name =  class_names[class_id]

    return class_name
        
    