const dropZone = document.getElementById('dropZone');
const imageInput = document.getElementById('imageInput');
const previewImage = document.getElementById('previewImage');
const promptText = document.querySelector('.drop-zone__prompt');
const uploadForm = document.getElementById('uploadForm');
const resultContainer = document.getElementById('resultContainer');
const debugContainer = document.getElementById('debugContainer');

// --- LÓGICA DE INTERFAZ Y VISTA PREVIA ---
if (dropZone) {
    dropZone.addEventListener('click', () => imageInput.click());

    imageInput.addEventListener('change', () => {
        if (imageInput.files.length) updatePreview(imageInput.files[0]);
    });

    dropZone.addEventListener('dragover', (e) => { 
        e.preventDefault(); 
        dropZone.classList.add('drop-zone--over'); 
    });

    ['dragleave', 'dragend'].forEach(type => {
        dropZone.addEventListener(type, () => dropZone.classList.remove('drop-zone--over'));
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        if (e.dataTransfer.files.length) {
            imageInput.files = e.dataTransfer.files;
            updatePreview(e.dataTransfer.files[0]);
        }
        dropZone.classList.remove('drop-zone--over');
    });
}

function updatePreview(file) {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
        previewImage.src = reader.result;
        previewImage.style.display = 'block';
        if (promptText) promptText.style.display = 'none';
    };
}

// --- CONEXIÓN DE ENVÍO CON EL BACKEND FLASK ---
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const submitBtn = document.getElementById('submitBtn');
    const resEstado = document.getElementById('resEstado');
    const resConfianza = document.getElementById('resConfianza');

    // Limpiar estados anteriores
    resultContainer.style.display = 'none';
    debugContainer.style.display = 'none';
    debugContainer.innerText = '';

    if (!imageInput.files.length) {
        alert('Por favor selecciona una imagen.');
        return;
    }

    // ¡SOLUCIÓN AQUÍ! Extraemos el archivo individual [0] para enviarlo correctamente
    const formData = new FormData();
    formData.append('file', imageInput.files[0]);

    submitBtn.innerText = 'Procesando en la IA...';
    submitBtn.disabled = true;

    try {
        // Petición POST directa hacia la ruta /predict de tu servidor Flask
        const response = await fetch('/predict', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            // Pintamos los datos mapeando las variables de tu Python
            resEstado.innerText = data.resultado;
            resConfianza.innerText = data.confianza;
            resultContainer.style.display = 'block';
        } else {
            // Captura errores de respuesta del servidor (Ej: Código 400 o 500)
            debugContainer.innerText = `Error del Servidor (Status ${response.status}):\n${data.error || JSON.stringify(data)}`;
            debugContainer.style.display = 'block';
        }
    } catch (error) {
        // Captura fallos de red o si el servidor no responde
        debugContainer.innerText = `Fallo de conexión o red:\n${error.message}`;
        debugContainer.style.display = 'block';
    } finally {
        submitBtn.innerText = 'Analizar Imagen';
        submitBtn.disabled = false;
    }
});
