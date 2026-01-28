// Funciones utilitarias generales

// Mostrar notificación
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => notification.classList.add('show'), 100);
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Formatear fecha
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('es-MX', options);
}

// Inicialización general
document.addEventListener('DOMContentLoaded', function() {
    console.log('Sistema de Gestión de Torneo de Fútbol cargado');
    
    // Agregar animaciones de entrada
    const elements = document.querySelectorAll('.equipo-card, .partido-card, .feature-item');
    elements.forEach((el, index) => {
        el.style.animationDelay = `${index * 0.05}s`;
        el.style.animation = 'fadeInUp 0.5s ease-out both';
    });
});

// Cerrar modal al hacer clic fuera
window.onclick = function(event) {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// Función para confirmar acciones
function confirmarAccion(mensaje) {
    return confirm(mensaje);
}

// Scroll suave
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Agregar efectos de hover mejorados
document.addEventListener('mouseover', function(e) {
    if (e.target.classList.contains('btn') || 
        e.target.classList.contains('equipo-card') ||
        e.target.classList.contains('partido-card')) {
        e.target.style.transform = 'translateY(-5px)';
    }
});

document.addEventListener('mouseout', function(e) {
    if (e.target.classList.contains('btn') || 
        e.target.classList.contains('equipo-card') ||
        e.target.classList.contains('partido-card')) {
        e.target.style.transform = 'translateY(0)';
    }
});
