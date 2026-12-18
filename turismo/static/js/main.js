/* ============================
   JavaScript Principal - Sistema de Turismo
   ============================ */

// Inicialización cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    initializeDarkMode();
    initializeFlatpickr();
    initializeAnimations();
    initializeAlerts();
    initializeRippleEffect();
    initializeUserAvatar();
    // Comentado: restoreMenuSectionsState(); - No usado en diseño simple
    // Comentado: initializeMenuSearch(); - No usado en diseño simple
});

/* ============================
   Modo Oscuro (Dark Mode)
   ============================ */
function initializeDarkMode() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    const body = document.body;
    
    // Cargar preferencia guardada o usar modo claro por defecto
    const savedTheme = localStorage.getItem('theme') || 'light';
    setTheme(savedTheme);
    
    // Event listener para el botón toggle
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            const currentTheme = body.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
            
            // Añadir efecto de ripple al botón
            createRipple(this, event);
        });
    }
}

function setTheme(theme) {
    const body = document.body;
    body.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    
    // Añadir clase para animación suave
    body.style.transition = 'background 0.3s ease, color 0.3s ease';
    
    // Disparar evento personalizado para otros componentes
    window.dispatchEvent(new CustomEvent('themeChanged', { 
        detail: { theme: theme } 
    }));
}

function getCurrentTheme() {
    return document.body.getAttribute('data-theme') || 'light';
}

// Función para escuchar cambios de tema en tiempo real
window.addEventListener('themeChanged', function(event) {
    console.log('Tema cambiado a:', event.detail.theme);
    
    // Aquí se pueden agregar acciones adicionales cuando cambie el tema
    // Por ejemplo, cambiar íconos específicos, ajustar gráficos, etc.
});

/* ============================
   Inicialización de Flatpickr
   ============================ */
function initializeFlatpickr() {
    flatpickr("input[type='date']", {
        dateFormat: "Y-m-d",
        locale: "es",
        altInput: true,
        altFormat: "Y-m-d",
        allowInput: true,
        theme: "material_blue"
    });
}

/* ============================
   Funciones de Navegación
   ============================ */

// Toggle de sidebar en móviles
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    sidebar.classList.toggle('show');
}

// Toggle de submenús
function toggleSubmenu(submenuId, button) {
    event.preventDefault();
    
    const submenu = document.getElementById(submenuId);
    const isExpanded = button.getAttribute('aria-expanded') === 'true';
    
    // Cerrar todos los otros submenús
    document.querySelectorAll('.submenu').forEach(menu => {
        if (menu.id !== submenuId) {
            menu.classList.remove('show');
        }
    });
    
    // Resetear todos los iconos
    document.querySelectorAll('.toggle-icon').forEach(icon => {
        icon.style.transform = 'rotate(0deg)';
    });
    
    // Toggle del submenú actual
    submenu.classList.toggle('show');
    button.setAttribute('aria-expanded', !isExpanded);
    
    // Rotar icono
    const icon = button.querySelector('.toggle-icon');
    if (submenu.classList.contains('show')) {
        icon.style.transform = 'rotate(180deg)';
    } else {
        icon.style.transform = 'rotate(0deg)';
    }
}

// Cerrar sidebar al hacer clic fuera (móviles)
document.addEventListener('click', function(event) {
    const sidebar = document.getElementById('sidebar');
    const menuBtn = document.querySelector('.mobile-menu-btn');
    
    if (window.innerWidth <= 768) {
        if (!sidebar.contains(event.target) && !menuBtn?.contains(event.target)) {
            sidebar.classList.remove('show');
        }
    }
});

/* ============================
   Animaciones
   ============================ */
function initializeAnimations() {
    // Aplicar animación de entrada a los elementos
    const elements = document.querySelectorAll('.nav-link, .modern-card');
    elements.forEach((element, index) => {
        element.style.animationDelay = `${index * 0.1}s`;
        element.classList.add('fade-in');
    });
}

/* ============================
   Gestión de Alertas
   ============================ */
function initializeAlerts() {
    // Auto-cerrar alertas después de 5 segundos
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            if (bootstrap.Alert) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        });
    }, 5000);
}

/* ============================
   Efecto Ripple
   ============================ */
function initializeRippleEffect() {
    // Efecto de partículas al hacer clic en botones
    document.addEventListener('click', function(e) {
        if (e.target.matches('.btn, .nav-link')) {
            createRipple(e);
        }
    });
    
    // Agregar estilo de ripple
    const rippleStyle = document.createElement('style');
    rippleStyle.textContent = `
        @keyframes ripple {
            to {
                transform: scale(10);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(rippleStyle);
}

function createRipple(e) {
    const ripple = document.createElement('div');
    ripple.style.position = 'absolute';
    ripple.style.borderRadius = '50%';
    ripple.style.background = 'rgba(102, 126, 234, 0.3)';
    ripple.style.transform = 'scale(0)';
    ripple.style.animation = 'ripple 0.6s linear';
    ripple.style.left = (e.pageX - 5) + 'px';
    ripple.style.top = (e.pageY - 5) + 'px';
    ripple.style.width = '10px';
    ripple.style.height = '10px';
    ripple.style.pointerEvents = 'none';
    ripple.style.zIndex = '9999';
    
    document.body.appendChild(ripple);
    
    setTimeout(() => {
        ripple.remove();
    }, 600);
}

/* ============================
   Interacciones del Usuario
   ============================ */
function initializeUserAvatar() {
    // Mostrar/ocultar información del usuario en el avatar
    const userAvatar = document.querySelector('.user-avatar');
    if (userAvatar) {
        userAvatar.addEventListener('click', function() {
            const userDetails = document.querySelector('.user-details');
            if (userDetails) {
                userDetails.classList.toggle('d-md-block');
                userDetails.classList.toggle('d-block');
            }
        });
    }
}

/* ============================
   Gestión del Menú Tipo Árbol
   ============================ */

// Toggle de secciones principales del menú
function toggleMenuSection(sectionId) {
    const section = document.querySelector(`[data-section="${sectionId}"]`);
    const allSections = document.querySelectorAll('.menu-section');
    
    if (!section) return;
    
    // Cerrar otras secciones si están abiertas (opcional - comentar para permitir múltiples abiertas)
    // allSections.forEach(sec => {
    //     if (sec !== section && sec.classList.contains('expanded')) {
    //         sec.classList.remove('expanded');
    //     }
    // });
    
    // Toggle de la sección actual
    section.classList.toggle('expanded');
    
    // Guardar estado en localStorage
    const expandedSections = Array.from(document.querySelectorAll('.menu-section.expanded'))
        .map(sec => sec.getAttribute('data-section'));
    localStorage.setItem('expandedMenuSections', JSON.stringify(expandedSections));
    
    // Efecto de animación suave
    const content = section.querySelector('.menu-section-content');
    const toggle = section.querySelector('.menu-section-toggle');
    
    if (section.classList.contains('expanded')) {
        // Calcular altura real del contenido
        content.style.maxHeight = content.scrollHeight + 'px';
    } else {
        content.style.maxHeight = '0px';
    }
}

// Restaurar estado de secciones expandidas al cargar la página
function restoreMenuSectionsState() {
    const savedSections = localStorage.getItem('expandedMenuSections');
    if (savedSections) {
        try {
            const expandedSections = JSON.parse(savedSections);
            expandedSections.forEach(sectionId => {
                const section = document.querySelector(`[data-section="${sectionId}"]`);
                if (section) {
                    section.classList.add('expanded');
                    const content = section.querySelector('.menu-section-content');
                    if (content) {
                        content.style.maxHeight = content.scrollHeight + 'px';
                    }
                }
            });
        } catch (e) {
            console.error('Error al restaurar estado del menú:', e);
        }
    } else {
        // Expandir la sección "Principal" por defecto
        const principalSection = document.querySelector('[data-section="principal"]');
        if (principalSection) {
            principalSection.classList.add('expanded');
            const content = principalSection.querySelector('.menu-section-content');
            if (content) {
                content.style.maxHeight = content.scrollHeight + 'px';
            }
        }
    }
}

// Función para expandir/colapsar todas las secciones
function toggleAllMenuSections(expand = true) {
    const allSections = document.querySelectorAll('.menu-section');
    allSections.forEach(section => {
        const content = section.querySelector('.menu-section-content');
        if (expand) {
            section.classList.add('expanded');
            content.style.maxHeight = content.scrollHeight + 'px';
        } else {
            section.classList.remove('expanded');
            content.style.maxHeight = '0px';
        }
    });
    
    // Guardar estado
    const expandedSections = expand 
        ? Array.from(allSections).map(sec => sec.getAttribute('data-section'))
        : [];
    localStorage.setItem('expandedMenuSections', JSON.stringify(expandedSections));
}

/* ============================
   Búsqueda en el Menú
   ============================ */
function initializeMenuSearch() {
    const searchInput = document.getElementById('menuSearch');
    const clearButton = document.getElementById('clearMenuSearch');
    
    if (!searchInput) return;
    
    let searchTimeout;
    
    // Búsqueda en tiempo real
    searchInput.addEventListener('input', function(e) {
        const searchTerm = e.target.value;
        
        // Mostrar/ocultar botón de limpiar
        clearButton.style.display = searchTerm ? 'flex' : 'none';
        
        // Debounce para mejorar rendimiento
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            searchInMenu(searchTerm);
        }, 300);
    });
    
    // Limpiar búsqueda
    clearButton.addEventListener('click', function() {
        searchInput.value = '';
        clearButton.style.display = 'none';
        searchInMenu('');
        searchInput.focus();
    });
    
    // Búsqueda con Enter
    searchInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            searchInMenu(e.target.value);
        }
        
        if (e.key === 'Escape') {
            searchInput.value = '';
            clearButton.style.display = 'none';
            searchInMenu('');
        }
    });
}

// Función mejorada para búsqueda en el menú con resaltado
function searchInMenu(searchTerm) {
    const term = searchTerm.toLowerCase().trim();
    const allLinks = document.querySelectorAll('.sidebar .nav-link');
    const allSections = document.querySelectorAll('.menu-section');
    
    // Limpiar resaltados previos
    allLinks.forEach(link => {
        const span = link.querySelector('span');
        if (span && span.dataset.originalText) {
            span.innerHTML = span.dataset.originalText;
        }
    });
    
    if (!term) {
        // Mostrar todo y restaurar estado
        allLinks.forEach(link => {
            link.style.display = '';
            link.closest('.nav-item').style.display = '';
        });
        allSections.forEach(section => section.style.display = '');
        restoreMenuSectionsState();
        return;
    }
    
    // Buscar coincidencias y resaltar
    let hasResults = false;
    allSections.forEach(section => {
        let sectionHasMatch = false;
        const links = section.querySelectorAll('.nav-link');
        
        // También buscar en el título de la sección
        const sectionTitle = section.querySelector('.menu-section-title span');
        const sectionText = sectionTitle ? sectionTitle.textContent.toLowerCase() : '';
        const sectionMatches = sectionText.includes(term);
        
        links.forEach(link => {
            const span = link.querySelector('span');
            if (!span) return;
            
            // Guardar texto original si no existe
            if (!span.dataset.originalText) {
                span.dataset.originalText = span.textContent;
            }
            
            const linkText = span.dataset.originalText.toLowerCase();
            const hasMatch = linkText.includes(term);
            
            if (hasMatch || sectionMatches) {
                // Mostrar enlace
                link.style.display = '';
                link.closest('.nav-item').style.display = '';
                sectionHasMatch = true;
                hasResults = true;
                
                // Resaltar texto coincidente
                if (hasMatch && !sectionMatches) {
                    const highlightedText = span.dataset.originalText.replace(
                        new RegExp(`(${term})`, 'gi'),
                        '<mark>$1</mark>'
                    );
                    span.innerHTML = highlightedText;
                }
            } else {
                // Ocultar enlace
                link.style.display = 'none';
                link.closest('.nav-item').style.display = 'none';
            }
        });
        
        // Mostrar/ocultar sección completa
        section.style.display = sectionHasMatch ? '' : 'none';
        
        // Si la sección tiene coincidencias, expandirla
        if (sectionHasMatch && section.classList.contains('menu-section')) {
            section.classList.add('expanded');
            const content = section.querySelector('.menu-section-content');
            if (content) {
                content.style.maxHeight = content.scrollHeight + 'px';
            }
        }
    });
    
    // Mostrar mensaje si no hay resultados
    if (!hasResults) {
        showToast('No se encontraron resultados para: ' + searchTerm, 'warning');
    }
}

/* ============================
   Utilidades Generales
   ============================ */

// Función para mostrar loading
function showLoading(show = true) {
    let loader = document.getElementById('globalLoader');
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'globalLoader';
        loader.innerHTML = `
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Cargando...</span>
            </div>
        `;
        loader.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            z-index: 9999;
            background: rgba(255,255,255,0.9);
            padding: 2rem;
            border-radius: 1rem;
        `;
        document.body.appendChild(loader);
    }
    loader.style.display = show ? 'block' : 'none';
}

// Función para confirmar acciones
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Función para mostrar toasts/notificaciones
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} position-fixed`;
    toast.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        max-width: 300px;
        animation: slideInRight 0.3s ease;
    `;
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close ms-2" onclick="this.parentElement.remove()"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-eliminar después de 3 segundos
    setTimeout(() => {
        if (toast.parentElement) {
            toast.remove();
        }
    }, 3000);
}

// Función para validar formularios
function validateForm(formSelector) {
    const form = document.querySelector(formSelector);
    if (!form) return false;
    
    let isValid = true;
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

// Función para formatear números como moneda
function formatCurrency(amount) {
    return new Intl.NumberFormat('es-PE', {
        style: 'currency',
        currency: 'PEN'
    }).format(amount);
}

// Función para formatear fechas
function formatDate(date) {
    return new Intl.DateTimeFormat('es-PE', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}

/* ============================
   Funciones para Tablas
   ============================ */

// Función para hacer tablas responsivas
function makeTableResponsive() {
    const tables = document.querySelectorAll('.table');
    tables.forEach(table => {
        if (!table.parentElement.classList.contains('table-responsive')) {
            const wrapper = document.createElement('div');
            wrapper.className = 'table-responsive';
            table.parentNode.insertBefore(wrapper, table);
            wrapper.appendChild(table);
        }
    });
}

// Función para filtrar tablas
function filterTable(input, tableSelector) {
    const filter = input.value.toLowerCase();
    const table = document.querySelector(tableSelector);
    const rows = table.querySelectorAll('tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(filter) ? '' : 'none';
    });
}

/* ============================
   Menú Simple - Nueva funcionalidad
   ============================ */

// Toggle simple para submenús
function toggleSimpleSubmenu(element, event) {
    event.preventDefault();
    
    const parentItem = element.closest('.nav-item');
    const submenu = parentItem.querySelector('.simple-submenu');
    const arrow = element.querySelector('.submenu-arrow');
    
    if (!submenu) return;
    
    // Cerrar otros submenús
    document.querySelectorAll('.simple-nav .has-submenu').forEach(item => {
        if (item !== parentItem && item.classList.contains('expanded')) {
            item.classList.remove('expanded');
            const otherSubmenu = item.querySelector('.simple-submenu');
            const otherArrow = item.querySelector('.submenu-arrow');
            if (otherSubmenu) otherSubmenu.style.maxHeight = '0px';
            if (otherArrow) otherArrow.style.transform = 'rotate(0deg)';
        }
    });
    
    // Toggle del submenú actual
    const isExpanded = parentItem.classList.contains('expanded');
    
    if (isExpanded) {
        // Cerrar
        parentItem.classList.remove('expanded');
        submenu.style.maxHeight = '0px';
        arrow.style.transform = 'rotate(0deg)';
    } else {
        // Abrir
        parentItem.classList.add('expanded');
        submenu.style.maxHeight = submenu.scrollHeight + 'px';
        arrow.style.transform = 'rotate(90deg)';
        
        // Efecto de entrada para los enlaces del submenú
        const submenuLinks = submenu.querySelectorAll('.submenu-link');
        submenuLinks.forEach((link, index) => {
            link.style.animationDelay = (index * 0.1) + 's';
            link.style.animation = 'none';
            setTimeout(() => {
                link.style.animation = 'slideInLeft 0.3s ease forwards';
            }, 10);
        });
    }
    
    // Efecto de ripple en el botón
    createRipple(element, event);
}

// Animación para los enlaces del submenú
const submenuAnimationStyle = document.createElement('style');
submenuAnimationStyle.textContent = `
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
`;
document.head.appendChild(submenuAnimationStyle);

/* ============================
   Exportar funciones globales
   ============================ */
window.TurismoSys = {
    toggleSidebar,
    toggleSubmenu,
    showLoading,
    confirmAction,
    showToast,
    validateForm,
    formatCurrency,
    formatDate,
    makeTableResponsive,
    filterTable,
    toggleMenuSection,
    toggleAllMenuSections,
    searchInMenu,
    toggleSimpleSubmenu  // Nueva función añadida
};
