// dibujar en el canvas

const $ = (query) => document.getElementById(query) 


const canvas = $("ai-canvas")
const ctx = canvas?.getContext("2d");


// botones & forms
const clearButton = $("clear-btn")
const submitButton = $("submit-btn")
const form = $("prediction-form")
const resultBox =  $("result-section")
const resultOut = $("result-output")

// 1. funcion de limpieza

function initCanvas(){
    if(ctx){
        ctx.fillStyle = "#fff" // <-- color del fondo del lienzo
        ctx.fillRect(0, 0, canvas.width, canvas.height) /// <-- el contexto ocupe todo el canvas
        ctx.strokeStyle = "#09090b"
        ctx.lineWidth = 12 /// <-- grosor de borde
        ctx.lineCap = "round" // <-- bordes redondeados
        ctx.lineJoin = "round"
    }

    resultOut.innerText = ""
    resultBox.classList.add("hidden")
}

initCanvas()





// 2. variables de dibujo --estado del dibujo--

let isDrawing = false
let lastX = 0
let lastY = 0

// 3. calcular las cordenadas exactas del puntero relativas al canvas

function getCoordinates(e){
    const rect =  canvas.getBoundingClientRect() // <-- informacion sobre propiedades de ese elemento (w, h, x, y, etc...)

    // console.log(e.clientX)
    const clientX = e.touches ? e.touches[0].clientX : e.clientX // <-- si es telefono se activa la propieda touches, sino usamos el .clientX que nos da la ubicacion del puntero en x

    const clientY = e.touches ? e.touches[0].clientY : e.clientY
    // console.log(clientX - rect.left, clientY - rect.top)

    return {
        x: clientX - rect.left, // <-- para que tome la posicion relativa al canvas. resta la posicion del borde izquierdo del canvas al punto actual para que sean coordenadas dentro del canvas solamente, el borde izquierdo arriba del canvas (0,0)
        y: clientY - rect.top
    }
    
}


function startDrawing(e){
    isDrawing = true // iniciamos a dibujar el trazo

    const coords = getCoordinates(e)
    lastX = coords.x
    lastY = coords.y
}


function draw(e){
    if (!isDrawing) return

    e.preventDefault()

    const coords = getCoordinates(e)

    // empezar los trazos
    ctx.beginPath()

    ctx.moveTo(lastX, lastY) // <-- punto anterior, punta del inicio del dibujo
    ctx.lineTo(coords.x, coords.y) // <-- linea recta hacia estos nuevos puntos
    ctx.stroke() // <-- traza una linea con las propiedades configuradas

    // actualiza variables

    lastX = coords.x
    lastY = coords.y
}


function stopDrawing(){
    isDrawing = false
}




async function transformImage(e){
    e.preventDefault()

    // 1. crear un canvas invisible para escalar la imagen al formato 28*28
    const miniCanvas = $("mini-canvas")
    miniCanvas.width = 28
    miniCanvas.height = 28
    miniCanvas.style.imageRendering = "pixelated"

    miniCanvas.style.display = "none"

    const miniCtx = miniCanvas.getContext("2d")

    // 2. pintar el fondo para evitar transparencias

    miniCtx.fillStyle = "#fff"
    miniCtx.fillRect(0, 0, miniCanvas.width, miniCanvas.height)


    // 3. Dibujar el contenido del canvas grande al pequeño
    miniCtx.drawImage(canvas, 0, 0, miniCanvas.width, miniCanvas.height)

    const blob = await new Promise(resolve => miniCanvas.toBlob(resolve, "image/png"))

    const result = sendReq(blob)
    
    return result
}


async function sendReq(image){
    const formData = new FormData()
    formData.append("file", image, "drawing.png")


    const response = await fetch("http://localhost:8000/predict", {
        method: "POST",
        body: formData
    })

    const data = await response.json()

    if (data.status !== "ok"){
        console.log("hubo un error")
        return
    }

    console.log(data)

    resultOut.innerText = data.class_name

    resultBox.classList.remove("hidden")

}
// 4. Escuchar eventos

canvas.addEventListener("mousedown", startDrawing) // <-- cuando se haga click
canvas.addEventListener("mousemove", draw) // <-- cuando el mouse se mueva manteniendo el click
canvas.addEventListener("mouseup", stopDrawing) // <-- cuando se levante el click
canvas.addEventListener("mouseleave", stopDrawing) // <-- si se sale del cavnas


// boton de limpieza 

clearButton.addEventListener("click", initCanvas)



// enviar

submitButton.addEventListener("click", transformImage)