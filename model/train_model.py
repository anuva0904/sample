import torch
import torch.nn as nn
import numpy as np


class LSTMModel(nn.Module):

    def __init__(self,input_dim=1,hidden_size=50,num_layers=2):
        super().__init__()

        self.lstm = nn.LSTM(input_dim,hidden_size,num_layers,batch_first=True)
        self.fc = nn.Linear(hidden_size,1)

    def forward(self,x):

        out,_ = self.lstm(x)
        last = out[:,-1,:]

        return self.fc(last).squeeze(1)


def predict_travel_time(model,seq,mean,std,device):

    seq = np.array(seq).reshape(1,len(seq),1)
    seq = (seq-mean)/(std+1e-8)

    with torch.no_grad():

        pred = model(
            torch.tensor(seq,dtype=torch.float32).to(device)
        )

    return pred.cpu().item()