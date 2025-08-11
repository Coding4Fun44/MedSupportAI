import torch
from torch import nn
import pandas as pd
import numpy as np
import sklearn
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader, TensorDataset
from torch.optim.lr_scheduler import ExponentialLR
from sklearn.preprocessing import LabelEncoder

covid19_df = pd.read_csv('backend/data/large_data.csv')
disease_df = pd.read_csv('backend/data/Final_Augmented_dataset_Diseases_and_Symptoms.csv')



covid19_df = covid19_df.rename(columns={
    'COUGH': 'cough',
    'MUSCLE_ACHES': 'muscle pain',
    'SORE_THROAT': 'sore throat',
    'FEVER': 'fever',
    'NAUSEA': 'nausea',
    'BMI': 'bmi',
    'DIARRHEA': 'diarrhea',
    'VOMITING': 'vomiting',
    'SHORTNESS_OF_BREATH': 'shortness of breath',
    'DIFFICULTY_BREATHING': 'difficulty breathing',
    'ITCHY_EYES': 'itchy eyelid',
    'ITCHY_INNER_EAR': 'itchy ear(s)',
    'SNEEZING': 'sneezing'
})

covid19_df = covid19_df.rename(columns={'TYPE': 'disease'})
disease_df = disease_df.rename(columns={'diseases': 'disease'})

covid19_symptoms = set(covid19_df.columns) - {"disease"}
disease_symptoms = set(disease_df.columns) - {"disease"}
all_symptoms = sorted(list(covid19_symptoms.union(disease_symptoms)))


covid19_df = covid19_df.reindex(columns=all_symptoms + ['disease'], fill_value=0)
disease_df = disease_df.reindex(columns=all_symptoms + ['disease'], fill_value=0)

combined = pd.concat([covid19_df, disease_df], ignore_index=True)

def training(combined):

    def accuracy_fn(y_true, y_pred):
        correct = torch.eq(y_true, y_pred).sum().item()
        acc = (correct / len(y_pred)) * 100
        return acc

    class DiseaseModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.layer_1 = nn.Linear(in_features=X_train_tensor.shape[1], out_features=64)
            self.layer_2 = nn.Linear(in_features=64, out_features=32)
            self.layer_3 = nn.Linear(in_features=32, out_features=len(np.unique(y)))
            self.relu = nn.ReLU()

        def forward(self, x):
            x = self.relu(self.layer_1(x))
            x = self.relu(self.layer_2(x))
            x = self.layer_3(x)
            return x
        
        
    X = combined.drop(columns=['disease']).values.astype(np.float32)
    if 'disease' not in combined.columns:
        raise ValueError("Expected column 'disease' not found. Got columns: " + str(combined.columns))

    y_raw = combined['disease'].values.ravel()

    le = LabelEncoder()
    y = le.fit_transform(y_raw).astype(np.int64)


    np.random.seed(42)
    indices = np.arange(X.shape[0])
    np.random.shuffle(indices)

    split_idx = int(0.8 * len(indices))
    train_idx, test_idx = indices[:split_idx], indices[split_idx:]

    X_train, y_train = X[train_idx], y[train_idx]
    X_test, y_test = X[test_idx], y[test_idx]

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    X_train_tensor = torch.tensor(X_train_scaled, dtype=torch.float32).to(device)
    y_train_tensor = torch.tensor(y_train, dtype=torch.long).to(device)

    X_test_tensor = torch.tensor(X_test_scaled, dtype=torch.float32).to(device)
    y_test_tensor = torch.tensor(y_test, dtype=torch.long).to(device)

    
    
    train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
    test_dataset = TensorDataset(X_test_tensor, y_test_tensor)

    BATCH_SIZE = 128

    train_dataloader = DataLoader(dataset=train_dataset,
                                batch_size=BATCH_SIZE,
                                shuffle=True,
                                num_workers=1)

    test_dataloader = DataLoader(dataset=test_dataset,
                             batch_size=BATCH_SIZE,
                             shuffle=False,
                             num_workers=1)


    
    model = DiseaseModel().to(device)
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(params=model.parameters(),
                             lr=0.01, weight_decay=1e-3)



    torch.manual_seed(42)
    torch.cuda.manual_seed(42)

    epochs = 1000

    for epoch in range(epochs):
        model.train()

        # Forward pass
        y_logits = model(X_train_tensor)
        y_pred = torch.argmax(y_logits, dim=1)

        # Loss and accuracy
        loss = loss_fn(y_logits, y_train_tensor)
        acc = accuracy_fn(y_train_tensor, y_pred)

        # Backward pass and optimization
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss = loss.item()
        train_acc = acc

        # === Test Diabetes ===
        model.eval()
        with torch.inference_mode():
            y_logits = model(X_test_tensor)
            y_pred = torch.argmax(y_logits, dim=1)

            test_loss = loss_fn(y_logits, y_test_tensor).item()
            test_acc = accuracy_fn(y_test_tensor, y_pred)

        if epoch % 100 == 0:
            print(f"Epoch: {epoch} | Loss: {train_loss:.5f}, Accuracy: {train_acc:.2f}% | "
                f"Test Loss: {test_loss:.5f}, Test Accuracy: {test_acc:.2f}%")
            
        symptoms_only = [col for col in combined.columns if col != "disease"]
        diseases = np.unique(y_raw) 
            
    return model, symptoms_only, diseases
    

    



"""
for epoch in range(epochs):
    model.train()
    train_loss, train_acc = 0, 0

    for batch, (X, y) in enumerate(train_dataloader):
        X, y = X.to(device), y.to(device)

        y_logits = model(X)
        y_pred = torch.argmax(y_pred, dim=1)

        loss = loss_fn(y_logits, y)
        train_loss += loss.item()

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_acc += ((y_pred == y).sum().item()/len(y_pred))

    train_loss = train_loss / len(train_dataloader)
    train_acc = train_acc / len(train_dataloader)

    model.eval()
    with torch.inference_mode():
        test_loss, test_acc = 0, 0

        for batch, (X, y) in enumerate(test_dataloader):
            X, y = X.to(device), y.to(device)

            y_logits = model(X)
            y_pred = torch.argmax(y_pred, dim=1)

            test_loss += loss_fn(y_logits, y).item()
            test_acc += ((y_pred == y).sum().item()/len(y_pred))

    test_loss = test_loss / len(test_dataloader)
    test_acc = test_acc / len(test_dataloader)

    if epoch % 100 == 0:
        print(f"Epoch: {epoch} | Loss: {train_loss:.5f}, Accuracy: {train_acc * 100:.2f}% | "
              f"Test Loss: {test_loss:.5f}, Test Accuracy: {test_acc * 100:.2f}%") 
        
"""