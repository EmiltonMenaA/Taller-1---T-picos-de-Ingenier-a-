/**
 * ========================================
 * CaféSteps - Frontend Application
 * ========================================
 * Aplicación front-end para interactuar con la API REST
 * - Gestión de productos
 * - Carrito de compras
 * - Órdenes
 * - Autenticación
 */

// ======================================
// CONFIGURACIÓN
// ======================================
const API_URL = 'http://localhost:8000';
let authToken = localStorage.getItem('authToken') || null;
let currentUser = JSON.parse(localStorage.getItem('currentUser') || 'null');
let cart = JSON.parse(localStorage.getItem('cart') || '[]');

// ======================================
// INICIALIZACIÓN
// ======================================
document.addEventListener('DOMContentLoaded', () => {
    updateAuthUI();
    loadDashboard();
    loadProducts();
    updateCartUI();
});

// ======================================
// AUTENTICACIÓN
// ======================================

/**
 * Abre modal de login.
 */
function openLoginModal() {
    document.getElementById('loginModal').classList.add('show');
}

/**
 * Cierra modal de login.
 */
function closeLoginModal() {
    document.getElementById('loginModal').classList.remove('show');
}

/**
 * Abre modal de registro.
 */
function openRegisterModal() {
    document.getElementById('registerModal').classList.add('show');
}

/**
 * Cierra modal de registro.
 */
function closeRegisterModal() {
    document.getElementById('registerModal').classList.remove('show');
}

/**
 * Alterna el menú desplegable de usuario.
 */
function toggleUserMenu() {
    const dropdown = document.getElementById('userDropdown');
    dropdown.style.display = dropdown.style.display === 'none' ? 'block' : 'none';
}

/**
 * Cambia a modal de registro desde login.
 */
function switchToRegister() {
    closeLoginModal();
    openRegisterModal();
}

/**
 * Cambia a modal de login desde registro.
 */
function switchToLogin() {
    closeRegisterModal();
    openLoginModal();
}

/**
 * Maneja el login del usuario.
 * @param {Event} event - Evento del formulario
 */
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        if (!response.ok) {
            throw new Error('Credenciales inválidas');
        }
        
        const data = await response.json();
        authToken = data.access_token;
        currentUser = data.user;
        
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        
        showToast(`¡Bienvenido ${currentUser.username}!`, 'success');
        closeLoginModal();
        updateAuthUI();
        loadDashboard();
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

/**
 * Maneja el registro del usuario.
 * @param {Event} event - Evento del formulario
 */
async function handleRegister(event) {
    event.preventDefault();
    
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    
    try {
        const response = await fetch(`${API_URL}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        
        if (!response.ok) {
            throw new Error('Error en el registro');
        }
        
        showToast('¡Registro exitoso! Inicia sesión', 'success');
        closeRegisterModal();
        openLoginModal();
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

/**
 * Cierra sesión del usuario actual.
 */
function logout() {
    authToken = null;
    currentUser = null;
    cart = [];
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    localStorage.removeItem('cart');
    
    showToast('Sesión cerrada', 'success');
    updateAuthUI();
    loadDashboard();
    updateCartUI();
}

/**
 * Actualiza la interfaz de autenticación.
 */
function updateAuthUI() {
    const userMenu = document.getElementById('userMenu');
    const dropdown = document.getElementById('userDropdown');
    const logoutBtn = document.getElementById('logoutBtn');
    
    if (currentUser && authToken) {
        userMenu.querySelector('a').textContent = `👤 ${currentUser.username}`;
        logoutBtn.style.display = 'block';
    } else {
        userMenu.querySelector('a').textContent = '👤 Usuario';
        logoutBtn.style.display = 'none';
    }
    
    dropdown.style.display = 'none';
}

// ======================================
// NAVEGACIÓN
// ======================================

/**
 * Muestra una sección y oculta las demás.
 * @param {string} sectionId - ID de la sección a mostrar
 */
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(sectionId).classList.add('active');
    
    if (sectionId === 'products') {
        loadProducts();
    } else if (sectionId === 'cart') {
        updateCartUI();
    } else if (sectionId === 'orders') {
        loadOrders();
    }
}

// ======================================
// DASHBOARD
// ======================================

/**
 * Carga información del dashboard.
 */
async function loadDashboard() {
    try {
        // Productos totales
        const productsResponse = await fetch(`${API_URL}/products`);
        const products = await productsResponse.json();
        document.getElementById('totalProducts').textContent = products.length;
        
        // Carrito
        document.getElementById('cartCount').textContent = cart.length;
        
        // Órdenes
        if (currentUser && authToken) {
            const ordersResponse = await fetch(`${API_URL}/orders`, {
                headers: { 'Authorization': `Bearer ${authToken}` }
            });
            if (ordersResponse.ok) {
                const orders = await ordersResponse.json();
                document.getElementById('totalOrders').textContent = orders.length;
            }
        } else {
            document.getElementById('totalOrders').textContent = 0;
        }
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// ======================================
// PRODUCTOS
// ======================================

let allProducts = [];

/**
 * Carga todos los productos de la API.
 */
async function loadProducts() {
    try {
        const response = await fetch(`${API_URL}/products`);
        if (!response.ok) throw new Error('Error al cargar productos');
        
        allProducts = await response.json();
        renderProducts(allProducts);
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

/**
 * Filtra productos según búsqueda y filtros.
 */
function filterProducts() {
    const search = document.getElementById('searchInput').value.toLowerCase();
    const brand = document.getElementById('brandFilter').value;
    const category = document.getElementById('categoryFilter').value;
    
    let filtered = allProducts.filter(p => {
        const matchSearch = p.name.toLowerCase().includes(search) ||
                           p.description.toLowerCase().includes(search);
        const matchBrand = !brand || p.brand === brand;
        const matchCategory = !category || p.category === category;
        
        return matchSearch && matchBrand && matchCategory;
    });
    
    renderProducts(filtered);
}

/**
 * Renderiza productos en el grid.
 * @param {Array} products - Lista de productos a renderizar
 */
function renderProducts(products) {
    const container = document.getElementById('productsList');
    
    if (products.length === 0) {
        container.innerHTML = '<p style="grid-column: 1/-1; text-align: center; padding: 40px;">No se encontraron productos</p>';
        return;
    }
    
    container.innerHTML = products.map(product => `
        <div class="product-card">
            <div class="product-image">👟</div>
            <div class="product-info">
                <div class="product-name">${product.name}</div>
                <div class="product-brand">${product.brand}</div>
                <div class="product-price">$${product.price.toFixed(2)}</div>
                <div class="product-stock">Stock: ${product.available_quantity}</div>
                <div class="product-actions">
                    <button class="btn btn-primary btn-add-cart" 
                            onclick="addToCart(${product.id}, '${product.name}', ${product.price})"
                            ${product.available_quantity === 0 ? 'disabled' : ''}>
                        Agregar al carrito
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

// ======================================
// CARRITO
// ======================================

/**
 * Agrega un producto al carrito.
 * @param {number} productId - ID del producto
 * @param {string} name - Nombre del producto
 * @param {number} price - Precio del producto
 */
function addToCart(productId, name, price) {
    if (!currentUser) {
        showToast('Debes iniciar sesión para comprar', 'error');
        openLoginModal();
        return;
    }
    
    const existing = cart.find(item => item.product_id === productId);
    
    if (existing) {
        existing.quantity += 1;
    } else {
        cart.push({
            product_id: productId,
            name,
            price,
            quantity: 1
        });
    }
    
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartUI();
    showToast(`${name} agregado al carrito`, 'success');
}

/**
 * Actualiza la interfaz del carrito.
 */
function updateCartUI() {
    const container = document.getElementById('cartItems');
    const totalItems = document.getElementById('cartTotalItems');
    const totalPrice = document.getElementById('cartTotal');
    const checkoutBtn = document.getElementById('checkoutBtn');
    
    if (cart.length === 0) {
        container.innerHTML = '<div class="cart-empty">Tu carrito está vacío</div>';
        totalItems.textContent = '0';
        totalPrice.textContent = '0.00';
        checkoutBtn.disabled = true;
        return;
    }
    
    let total = 0;
    container.innerHTML = cart.map(item => {
        const subtotal = item.price * item.quantity;
        total += subtotal;
        return `
            <div class="cart-item">
                <div class="cart-item-info">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">$${item.price.toFixed(2)}</div>
                </div>
                <div class="cart-item-quantity">
                    <button class="quantity-btn" onclick="updateQuantity(${item.product_id}, -1)">-</button>
                    <span>${item.quantity}</span>
                    <button class="quantity-btn" onclick="updateQuantity(${item.product_id}, 1)">+</button>
                </div>
                <button class="remove-btn" onclick="removeFromCart(${item.product_id})">Eliminar</button>
            </div>
        `;
    }).join('');
    
    totalItems.textContent = cart.length;
    totalPrice.textContent = total.toFixed(2);
    checkoutBtn.disabled = false;
    document.getElementById('cartTotalItems').textContent = cart.reduce((sum, item) => sum + item.quantity, 0);
}

/**
 * Actualiza la cantidad de un producto en el carrito.
 * @param {number} productId - ID del producto
 * @param {number} delta - Cambio en la cantidad (+1 o -1)
 */
function updateQuantity(productId, delta) {
    const item = cart.find(i => i.product_id === productId);
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) {
            removeFromCart(productId);
        } else {
            localStorage.setItem('cart', JSON.stringify(cart));
            updateCartUI();
        }
    }
}

/**
 * Elimina un producto del carrito.
 * @param {number} productId - ID del producto a eliminar
 */
function removeFromCart(productId) {
    cart = cart.filter(item => item.product_id !== productId);
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartUI();
    showToast('Producto eliminado del carrito', 'success');
}

/**
 * Vacía completamente el carrito.
 */
function clearCart() {
    if (confirm('¿Deseas vaciar el carrito?')) {
        cart = [];
        localStorage.removeItem('cart');
        updateCartUI();
        showToast('Carrito vaciado', 'success');
    }
}

/**
 * Inicia el proceso de checkout.
 */
function checkout() {
    if (!currentUser) {
        showToast('Debes iniciar sesión', 'error');
        return;
    }
    
    if (cart.length === 0) {
        showToast('El carrito está vacío', 'error');
        return;
    }
    
    const total = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    document.getElementById('checkoutTotal').textContent = `Total: $${total.toFixed(2)}`;
    document.getElementById('checkoutEmail').value = currentUser.email || '';
    
    document.getElementById('checkoutModal').classList.add('show');
}

/**
 * Cierra el modal de checkout.
 */
function closeCheckoutModal() {
    document.getElementById('checkoutModal').classList.remove('show');
}

/**
 * Maneja el proceso de pago.
 * @param {Event} event - Evento del formulario
 */
async function handleCheckout(event) {
    event.preventDefault();
    
    if (!authToken) {
        showToast('No autorizado', 'error');
        return;
    }
    
    const email = document.getElementById('checkoutEmail').value;
    
    try {
        const response = await fetch(`${API_URL}/orders/checkout`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ shipping_email: email })
        });
        
        if (!response.ok) {
            throw new Error('Error al procesar pago');
        }
        
        const order = await response.json();
        cart = [];
        localStorage.removeItem('cart');
        updateCartUI();
        closeCheckoutModal();
        
        showToast('¡Pago procesado exitosamente!', 'success');
        loadOrders();
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

// ======================================
// ÓRDENES
// ======================================

/**
 * Carga todas las órdenes del usuario actual.
 */
async function loadOrders() {
    if (!authToken) {
        document.getElementById('ordersList').innerHTML = 
            '<p style="text-align: center;">Inicia sesión para ver tus órdenes</p>';
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/orders`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar órdenes');
        
        const orders = await response.json();
        renderOrders(orders);
        
    } catch (error) {
        showToast(error.message, 'error');
    }
}

/**
 * Renderiza las órdenes del usuario.
 * @param {Array} orders - Lista de órdenes
 */
function renderOrders(orders) {
    const container = document.getElementById('ordersList');
    
    if (orders.length === 0) {
        container.innerHTML = '<p style="text-align: center;">No tienes órdenes aún</p>';
        return;
    }
    
    container.innerHTML = orders.map(order => `
        <div class="order-card">
            <div class="order-id">Orden #${order.id}</div>
            <div class="order-date">${new Date(order.created_at).toLocaleDateString()}</div>
            <span class="order-status ${order.status.toLowerCase()}">
                ${order.status.toUpperCase()}
            </span>
            <div class="order-total">Total: $${order.total_amount.toFixed(2)}</div>
        </div>
    `).join('');
}

// ======================================
// NOTIFICACIONES
// ======================================

/**
 * Muestra una notificación toast.
 * @param {string} message - Mensaje a mostrar
 * @param {string} type - Tipo de notificación: 'success', 'error', 'info'
 */
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// ======================================
// EVENT LISTENERS GLOBALES
// ======================================

/**
 * Cierra modales al hacer click fuera de ellos.
 */
window.onclick = function(event) {
    const loginModal = document.getElementById('loginModal');
    const registerModal = document.getElementById('registerModal');
    const checkoutModal = document.getElementById('checkoutModal');
    
    if (event.target === loginModal) {
        loginModal.classList.remove('show');
    }
    if (event.target === registerModal) {
        registerModal.classList.remove('show');
    }
    if (event.target === checkoutModal) {
        checkoutModal.classList.remove('show');
    }
}
