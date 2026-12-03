
import torch.nn as nn


class ImagesModel(nn.Module):

    def __init__(self,dropout_rate: float = 0.2, activation_fn: str = "ReLU"):
        super(ImagesModel, self).__init__()

        self.dropout_rate = dropout_rate
        self.activation_fn = activation_fn

        ### capa para aplanar el tensor de forma (1, 28, 28) a un vector de 784 valores

        self.flatten = nn.Flatten()


        ## otra forma de crear una red densa
        self.activation_fn = build_activation_fn(activation_fn)
        

        self.network = nn.Sequential(
            ## 1ra conexion (capa de entrada a la capa oculta)
            nn.Linear(in_features=28 * 28,out_features=50),
            nn.BatchNorm1d(num_features=50),
            self.activation_fn,
            nn.Dropout(p=dropout_rate),


            ## 2da conexion de capa oculta 1 y 2
            nn.Linear(in_features=50,out_features=50),
            nn.BatchNorm1d(num_features=50),
            self.activation_fn,
            nn.Dropout(p=dropout_rate),


            ## capa de salida (la capa de salida no lleva batch norm, ni dropout )

            nn.Linear(in_features=50, out_features=10)           
            )

    def forward(self, x):
        x = self.flatten(x)
        logits = self.network(x)
        return logits


        # model = nn.Sequential

def build_activation_fn(name):

    types_fn = {
        "ReLU": nn.ReLU,
        "GELU": nn.GELU
        }

    if name in types_fn:
        return types_fn[name]()

    raise ValueError(f"La funcion de activacion {name} aun no esta disponible!")



