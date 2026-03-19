const API_URL = "http://localhost:8000";

async function cargarProductos() {
    const res = await fetch(`${API_URL}/productos`);
    const data = await res.json();

    console.log("Productos:", data);

    const lista = document.getElementById("productos");
    lista.innerHTML = "";

    data.forEach(p => {
        const item = document.createElement("li");
        item.textContent = `${p.name} | 💰 $${p.price} | 📦 Stock: ${p.stock} | ${p.active ? "🟢 Activo" : "🔴 Inactivo"}`;
        lista.appendChild(item);
    });
}

async function ejecutarSync() {
    await fetch(`${API_URL}/sync`, {
        method: "POST",
        headers: {
            "x-api-key": "supersecreta123"
        }
    });

    alert("Sync ejecutado 🚀");
}

async function cargarValor() {
    const res = await fetch(`${API_URL}/inventario/valor`);
    const data = await res.json();

    document.getElementById("valor").textContent = `$${data.valor_total}`;
}


async function verEstado() {
    const res = await fetch(`${API_URL}/sync/status`);
    const data = await res.json();

    document.getElementById("estado").textContent = data.estado;
}


async function cargarLogs() {
    const res = await fetch(`${API_URL}/sync/logs`);
    const data = await res.json();

    const lista = document.getElementById("logs");
    lista.innerHTML = "";

    data.forEach(log => {
        const item = document.createElement("li");
        item.textContent = `Status: ${log.status} | Procesados: ${log.productos_procesados}`;
        lista.appendChild(item);
    });
}


let chart = null;

async function cargarGrafica() {
    const res = await fetch(`${API_URL}/productos`);
    const data = await res.json();

    let activos = 0;
    let agotados = 0;

    data.forEach(p => {
        if (p.stock > 0 && p.active) {
            activos++;
        } else if (p.stock === 0) {
            agotados++;
        }
    });

    const ctx = document.getElementById('graficaProductos');

    // 🔥 destruir gráfica anterior si existe
    if (chart) {
        chart.destroy();
    }

    chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Activos', 'Agotados'],
            datasets: [{
                label: 'Cantidad de productos',
                data: [activos, agotados],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true
        }
    });
}


async function actualizarDashboard() {
    await cargarProductos();
    await verEstado();
    await cargarValor();
    await cargarGrafica();
    actualizarHora();
}

// Ejecutar cada 10 segundos
setInterval(actualizarDashboard, 10000);

window.onload = () => {
    actualizarDashboard();
};


function actualizarHora() {
    const ahora = new Date().toLocaleTimeString();
    document.getElementById("ultima-actualizacion").textContent =
        `Última actualización: ${ahora}`;
}