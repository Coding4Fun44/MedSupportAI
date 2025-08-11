import torch
from torch import nn
import pandas as pd
import numpy as np
import sklearn
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader, TensorDataset
from torch.optim.lr_scheduler import ExponentialLR

diabetes_df = pd.read_csv('backend/data/diabetes_prediction_dataset.csv')
stroke_df = pd.read_csv('backend/data/healthcare-dataset-stroke-data.csv')

stroke_df = stroke_df.drop(columns=['id'])
stroke_df = stroke_df.dropna()
stroke_df = stroke_df[stroke_df["work_type"] != "children"]

stroke_df['gender'] = stroke_df['gender'].map({'Male': 0, 'Female': 1, 'Other': 2})
stroke_df['ever_married'] = stroke_df['ever_married'].map({'No': 0, 'Yes': 1})
stroke_df['work_type'] = stroke_df['work_type'].map({'children': 0, 'Govt_job': 1, 'Never_worked': 2, 'Private': 3, 'Self-employed': 4})
stroke_df['Residence_type'] = stroke_df['Residence_type'].map({'Rural': 0, 'Urban': 1})
stroke_df['smoking_status'] = stroke_df['smoking_status'].map({'formerly smoked': 0, 'never smoked': 1, 'smokes': 2, 'Unknown': 3})

diabetes_df['smoking_status'] = diabetes_df['smoking_status'].replace({
    'never': 'never smoked',
    'current': 'smokes',
    'former': 'formerly smoked',
    'not current': 'formerly smoked',
    'No Info': 'Unknown'
})
diabetes_df['smoking_status'] = diabetes_df['smoking_status'].map({'formerly smoked': 0, 'never smoked': 1, 'smokes': 2, 'Unknown': 3})
diabetes_df['gender'] = diabetes_df['gender'].map({'Male': 0, 'Female': 1, 'Other': 2})
diabetes_X = diabetes_df.drop(columns=['diabetes']).values.astype(np.float32)
diabetes_y = diabetes_df[['diabetes']].values.astype(np.float32)

stroke_X = stroke_df.drop(columns=['stroke']).values.astype(np.float32)
stroke_y = stroke_df[['stroke']].values.astype(np.float32)

np.random.seed(42)
indices = np.arange(diabetes_X.shape[0])
np.random.shuffle(indices)

split_idx = int(0.8 * len(indices))
train_idx, test_idx = indices[:split_idx], indices[split_idx:]

diabetes_X_train, diabetes_y_train = diabetes_X[train_idx], diabetes_y[train_idx]
diabetes_X_test, diabetes_y_test = diabetes_X[test_idx], diabetes_y[test_idx]

indices = np.arange(stroke_X.shape[0])
np.random.shuffle(indices)
split_idx = int(0.8 * len(indices))
train_idx, test_idx = indices[:split_idx], indices[split_idx:]

stroke_X_train, stroke_y_train = stroke_X[train_idx], stroke_y[train_idx]
stroke_X_test, stroke_y_test = stroke_X[test_idx], stroke_y[test_idx]

# For diabetes
scaler_diabetes = StandardScaler()
diabetes_X_train_scaled = scaler_diabetes.fit_transform(diabetes_X_train)
diabetes_X_test_scaled = scaler_diabetes.transform(diabetes_X_test)

# For stroke
scaler_stroke = StandardScaler()
stroke_X_train_scaled = scaler_stroke.fit_transform(stroke_X_train)
stroke_X_test_scaled = scaler_stroke.transform(stroke_X_test)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

diabetes_X_train_tensor = torch.tensor(diabetes_X_train_scaled, dtype=torch.float32).to(device)
diabetes_y_train_tensor = torch.tensor(diabetes_y_train, dtype=torch.float32).to(device)

diabetes_X_test_tensor = torch.tensor(diabetes_X_test_scaled, dtype=torch.float32).to(device)
diabetes_y_test_tensor = torch.tensor(diabetes_y_test, dtype=torch.float32).to(device)

stroke_X_train_tensor = torch.tensor(stroke_X_train_scaled, dtype=torch.float32).to(device)
stroke_y_train_tensor = torch.tensor(stroke_y_train, dtype=torch.float32).to(device)

stroke_X_test_tensor = torch.tensor(stroke_X_test_scaled, dtype=torch.float32).to(device)
stroke_y_test_tensor = torch.tensor(stroke_y_test, dtype=torch.float32).to(device)



class HealthRiskModel(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.layer_1 = nn.Linear(in_features=input_dim, out_features=32)
        self.layer_2 = nn.Linear(in_features=32, out_features=16)
        self.layer_3 = nn.Linear(in_features=16, out_features=1)  # 2 outputs → diabetes, stroke
        self.relu = nn.ReLU()

    def forward(self, x):
        x = self.relu(self.layer_1(x))
        x = self.relu(self.layer_2(x))
        x = self.layer_3(x)  # final output → logits
        return x  # return raw logits → use BCEWithLogitsLoss during training
    
diabetes_train_dataset = TensorDataset(diabetes_X_train_tensor, diabetes_y_train_tensor)
diabetes_test_dataset = TensorDataset(diabetes_X_test_tensor, diabetes_y_test_tensor)

stroke_train_dataset = TensorDataset(stroke_X_train_tensor, stroke_y_train_tensor)
stroke_test_dataset = TensorDataset(stroke_X_test_tensor, stroke_y_test_tensor)

BATCH_SIZE = 32

diabetes_train_dataloader = DataLoader(dataset=diabetes_train_dataset,
                                       batch_size=BATCH_SIZE,
                                       shuffle=True,
                                       num_workers=0)

diabetes_test_dataloader = DataLoader(dataset=diabetes_test_dataset,
                                       batch_size=BATCH_SIZE,
                                       shuffle=False,
                                       num_workers=0)

stroke_train_dataloader = DataLoader(dataset=stroke_train_dataset,
                                       batch_size=BATCH_SIZE,
                                       shuffle=True,
                                       num_workers=0)

stroke_test_dataloader = DataLoader(dataset=stroke_test_dataset,
                                       batch_size=BATCH_SIZE,
                                       shuffle=False,
                                       num_workers=0)

diabetes_input_dim = diabetes_X_train_tensor.shape[1]
diabetes_model = HealthRiskModel(diabetes_input_dim).to(device)
loss_fn = nn.BCEWithLogitsLoss()
diabetes_optimizer = torch.optim.Adam(params=diabetes_model.parameters(),
                             lr=0.01, weight_decay=1e-3)
diabetes_scheduler = ExponentialLR(diabetes_optimizer, gamma=0.95)

stroke_input_dim = stroke_X_train_tensor.shape[1]
stroke_model = HealthRiskModel(stroke_input_dim).to(device)
loss_fn = nn.BCEWithLogitsLoss()
stroke_optimizer = torch.optim.Adam(params=stroke_model.parameters(),
                             lr=0.001)


def accuracy_fn(y_true, y_pred):
  correct = torch.eq(y_true, y_pred).sum().item()
  acc = (correct / len(y_pred)) * 100
  return acc

torch.manual_seed(42)
torch.cuda.manual_seed(42)

epochs = 1000

for epoch in range(epochs):
    # === Train Diabetes ===
    diabetes_model.train()

    # Forward pass
    y_logits = diabetes_model(diabetes_X_train_tensor)
    y_pred = torch.round(torch.sigmoid(y_logits))

    # Loss and accuracy
    loss = loss_fn(y_logits, diabetes_y_train_tensor)
    acc = accuracy_fn(diabetes_y_train_tensor, y_pred)

    # Backward pass and optimization
    diabetes_optimizer.zero_grad()
    loss.backward()
    diabetes_optimizer.step()

    train_loss = loss.item()
    train_acc = acc

    # === Test Diabetes ===
    diabetes_model.eval()
    with torch.inference_mode():
        y_logits = diabetes_model(diabetes_X_test_tensor)
        y_pred = torch.round(torch.sigmoid(y_logits))

        test_loss = loss_fn(y_logits, diabetes_y_test_tensor).item()
        test_acc = accuracy_fn(diabetes_y_test_tensor, y_pred)

    if epoch % 100 == 0:
        print(f"For Diabetes:\n")
        print(f"Epoch: {epoch} | Loss: {train_loss:.5f}, Accuracy: {train_acc:.2f}% | "
              f"Test Loss: {test_loss:.5f}, Test Accuracy: {test_acc:.2f}%")

    # === Stroke Training ===
    stroke_model.train()
    y_logits = stroke_model(stroke_X_train_tensor)
    y_pred = torch.round(torch.sigmoid(y_logits))

    loss = loss_fn(y_logits, stroke_y_train_tensor)
    acc = accuracy_fn(stroke_y_train_tensor, y_pred)

    stroke_optimizer.zero_grad()
    loss.backward()
    stroke_optimizer.step()

    train_loss = loss.item()
    train_acc = acc

    # === Stroke Testing ===
    stroke_model.eval()
    with torch.inference_mode():
        y_logits = stroke_model(stroke_X_test_tensor)
        y_pred = torch.round(torch.sigmoid(y_logits))

        test_loss = loss_fn(y_logits, stroke_y_test_tensor).item()
        test_acc = accuracy_fn(stroke_y_test_tensor, y_pred)

    if epoch % 100 == 0:
        print(f"For Stroke:\n")
        print(f"Epoch: {epoch} | Loss: {train_loss:.5f}, Accuracy: {train_acc:.2f}% | "
              f"Test Loss: {test_loss:.5f}, Test Accuracy: {test_acc:.2f}%")
