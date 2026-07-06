import os
from flask import Flask, render_template, request, jsonify
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

app = Flask(__name__)

# 1. RECONSTRUIR LA ARQUITECTURA EXACTA DEL MODELO (CORREGIDO PARA VERSIONES NUEVAS)
def cargar_modelo():
    model = models.mobilenet_v2(weights=None)
    
    # CORRECCIÓN: En las versiones nuevas, accedemos al índice [1] del Sequential para obtener in_features
    num_features = model.classifier[1].in_features
    
    # Reconstruimos la secuencia con Dropout idéntica a tu entrenamiento
    model.classifier = nn.Sequential(
        nn.Linear(num_features, 128),
        nn.ReLU(),
        nn.Dropout(0.5),  
        nn.Linear(128, 1),
        nn.Sigmoid()
    )
    
    ruta_modelo = 'modelo_esofago.pt'
    if os.path.exists(ruta_modelo):
        model.load_state_dict(torch.load(ruta_modelo, map_location=torch.device('cpu')))
        print("¡Modelo clínico de PyTorch cargado correctamente en memoria!")
    else:
        print(f"ADVERTENCIA CRÍTICA: No se encontró el archivo '{ruta_modelo}' en la raíz.")
        
    model.eval() 
    return model

# Inicializar cerebro de la IA al arrancar Flask
ia_model = cargar_modelo()

# 2. TRANSFORMACIONES REQUERIDAS PARA EL DIAGNÓSTICO
transformacion_imagen = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

@app.route('/')
def index():
    return render_template('index.html')

# Ruta API: Recibe la imagen enviada por Fetch desde JavaScript
@app.route('/predict', methods=['POST'])
def predict():
    clave_archivo = None
    if 'file' in request.files:
        clave_archivo = 'file'
    elif 'myFile' in request.files:
        clave_archivo = 'myFile'
        
    if not clave_archivo:
        return jsonify({'error': 'No se recibió ninguna imagen en el servidor médico.'}), 400
        
    file = request.files[clave_archivo]
    if file.filename == '':
        return jsonify({'error': 'El archivo seleccionado está vacío.'}), 400

    try:
        # 3. PROCESAMIENTO MULTICANAL EN MEMORIA
        img = Image.open(file.stream).convert('RGB')
        img_tensor = transformacion_imagen(img).unsqueeze(0) 

        # 4. INFERENCIA Y EVALUACIÓN DE PROBABILIDADES
        with torch.no_grad():
            salida = ia_model(img_tensor)
            probabilidad = salida.item() 

        # ORDEN ALFABÉTICO REASIGNADO:
        # Clase 0 ('esofago_con_lesion') -> Valores menores a 0.5
        # Clase 1 ('esofago_sano')        -> Valores mayores o iguales a 0.5
        if probabilidad < 0.5:
            resultado = "Posible lesión o anomalía detectada en el esófago. Se sugiere revisión médica."
            confianza = f"{(1 - probabilidad) * 100:.2f}%"
        else:
            resultado = "Tejido esofágico normal (Sano)."
            confianza = f"{probabilidad * 100:.2f}%"

        return jsonify({
            'resultado': resultado,
            'confianza': confianza,
            'archivo_procesado': file.filename
        })

    except Exception as e:
        return jsonify({'error': f'Fallo en el motor de inferencia de PyTorch: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
