/**
 * Taskflow - App Logic (Vanilla JS)
 */

document.addEventListener('DOMContentLoaded', () => {
    // ----------------------------------------------------
    // CORREÇÃO PROBLEMA 1 (Prevenir flashes de layout no recarregamento F5):
    // Verifica se há um usuário ativo no localStorage e ajusta a exibição das
    // telas de forma síncrona antes da primeira renderização da página.
    // ----------------------------------------------------
    const initialUser = JSON.parse(localStorage.getItem('currentUser'));
    if (initialUser) {
        const loginEl = document.getElementById('screenLogin');
        const dashEl = document.getElementById('screenDashboard');
        if (loginEl) {
            loginEl.classList.add('hidden');
            loginEl.classList.remove('scale-100', 'opacity-100');
        }
        if (dashEl) {
            dashEl.classList.remove('hidden', 'scale-95', 'opacity-0');
            dashEl.classList.add('scale-100', 'opacity-100');
        }
    }

    // ----------------------------------------------------
    // 1. DATABASE SETUP & INITIALIZATION
    // ----------------------------------------------------
    const db = {
        getUsers: () => JSON.parse(localStorage.getItem('users')) || [],
        setUsers: (users) => localStorage.setItem('users', JSON.stringify(users)),
        getTodos: () => JSON.parse(localStorage.getItem('todos')) || [],
        setTodos: (todos) => localStorage.setItem('todos', JSON.stringify(todos)),
        getCurrentUser: () => JSON.parse(localStorage.getItem('currentUser')) || null,
        setCurrentUser: (user) => localStorage.setItem('currentUser', JSON.stringify(user)),
        clearCurrentUser: () => localStorage.removeItem('currentUser')
    };

    // Inicializa o banco de dados local caso não exista
    if (!localStorage.getItem('users')) db.setUsers([]);
    if (!localStorage.getItem('todos')) db.setTodos([]);

    // Estado da Aplicação
    let currentUser = db.getCurrentUser();
    let currentFilter = 'all'; // 'all' | 'pending' | 'completed'

    // ----------------------------------------------------
    // 2. DOM ELEMENT REFERENCES
    // ----------------------------------------------------
    // Telas
    const screenLogin = document.getElementById('screenLogin');
    const screenRegister = document.getElementById('screenRegister');
    const screenDashboard = document.getElementById('screenDashboard');

    // Menu do Usuário & Header
    const userMenu = document.getElementById('userMenu');
    const userNameDisplay = document.getElementById('userNameDisplay');
    const userAvatar = document.getElementById('userAvatar');
    const btnLogout = document.getElementById('btnLogout');

    // Gatilhos de Navegação
    const btnGoToRegister = document.getElementById('btnGoToRegister');
    const btnGoToLogin = document.getElementById('btnGoToLogin');

    // Formulários
    const formLogin = document.getElementById('formLogin');
    const formRegister = document.getElementById('formRegister');
    const formTodo = document.getElementById('formTodo');

    // Inputs e Erros: Login
    const loginEmail = document.getElementById('loginEmail');
    const loginPassword = document.getElementById('loginPassword');
    const errorLoginEmail = document.getElementById('errorLoginEmail');
    const errorLoginPassword = document.getElementById('errorLoginPassword');
    const loginGlobalError = document.getElementById('loginGlobalError');
    const loginGlobalErrorMsg = document.getElementById('loginGlobalErrorMsg');

    // Inputs e Erros: Cadastro
    const registerName = document.getElementById('registerName');
    const registerEmail = document.getElementById('registerEmail');
    const registerPassword = document.getElementById('registerPassword');
    const errorRegisterName = document.getElementById('errorRegisterName');
    const errorRegisterEmail = document.getElementById('errorRegisterEmail');
    const errorRegisterPassword = document.getElementById('errorRegisterPassword');

    // Inputs e Erros: Tarefas (Todo)
    const todoTitle = document.getElementById('todoTitle');
    const todoType = document.getElementById('todoType');
    const todoDesc = document.getElementById('todoDesc');
    const errorTodoTitle = document.getElementById('errorTodoTitle');

    // Informações do Painel Principal
    const dashboardWelcomeName = document.getElementById('dashboardWelcomeName');
    const statPending = document.getElementById('statPending');
    const statCompleted = document.getElementById('statCompleted');

    // Botões de Filtros
    const filterAll = document.getElementById('filterAll');
    const filterPending = document.getElementById('filterPending');
    const filterCompleted = document.getElementById('filterCompleted');

    // Listagem de Tarefas
    const todoList = document.getElementById('todoList');
    const todoEmptyState = document.getElementById('todoEmptyState');
    const emptyStateText = document.getElementById('emptyStateText');

    // ----------------------------------------------------
    // 3. NAVIGATION & SCREEN RENDERING
    // ----------------------------------------------------
    function showScreen(screenId) {
        // Esconde todas as telas
        [screenLogin, screenRegister, screenDashboard].forEach(screen => {
            if (screen) {
                screen.classList.add('hidden');
                screen.classList.remove('scale-100', 'opacity-100');
                screen.classList.add('scale-95', 'opacity-0');
            }
        });

        // Mostra a tela solicitada com animação
        const activeScreen = document.getElementById(screenId);
        if (activeScreen) {
            activeScreen.classList.remove('hidden');
            setTimeout(() => {
                activeScreen.classList.remove('scale-95', 'opacity-0');
                activeScreen.classList.add('scale-100', 'opacity-100');
            }, 10);
        }

        // Controle de visibilidade do menu superior
        if (currentUser) {
            if (userMenu) userMenu.classList.remove('hidden');
            if (userNameDisplay) userNameDisplay.textContent = currentUser.name;
            if (userAvatar) userAvatar.textContent = currentUser.name.charAt(0).toUpperCase();
        } else {
            if (userMenu) userMenu.classList.add('hidden');
        }
    }

    /**
     * CORREÇÃO PROBLEMA 1: Inicializa o aplicativo configurando o estado do
     * usuário logado e garantindo a aplicação correta dos estilos dos botões
     * de filtro no carregamento inicial (F5) para evitar estados inconsistentes.
     */
    function initApp() {
        currentUser = db.getCurrentUser();
        if (currentUser) {
            if (dashboardWelcomeName) dashboardWelcomeName.textContent = currentUser.name;
            showScreen('screenDashboard');
            setFilter(currentFilter);
        } else {
            showScreen('screenLogin');
        }
    }

    // Alternar telas listeners
    if (btnGoToRegister) {
        btnGoToRegister.addEventListener('click', () => {
            clearFormErrors();
            formLogin.reset();
            showScreen('screenRegister');
        });
    }

    if (btnGoToLogin) {
        btnGoToLogin.addEventListener('click', () => {
            clearFormErrors();
            formRegister.reset();
            showScreen('screenLogin');
        });
    }

    // ----------------------------------------------------
    // 4. FORM VALIDATION UTILITIES
    // ----------------------------------------------------
    
    /**
     * CORREÇÃO PROBLEMA 2: Modificado para tratar a substituição das classes 
     * de bordas do Tailwind, removendo a borda padrão e aplicando a borda de 
     * erro vermelha diretamente no elemento input irmão anterior.
     */
    function showError(element, msg) {
        if (!element) return;
        element.textContent = msg;
        element.classList.remove('hidden');
        const input = element.previousElementSibling;
        if (input) {
            input.classList.remove('border-slate-700/60');
            input.classList.add('border-rose-500', 'focus:border-rose-500', 'focus:ring-rose-500');
        }
    }

    /**
     * CORREÇÃO PROBLEMA 2: Modificado para restaurar o estado visual original
     * das bordas padrão do input quando o erro for limpo.
     */
    function hideError(element) {
        if (!element) return;
        element.classList.add('hidden');
        element.textContent = '';
        const input = element.previousElementSibling;
        if (input) {
            input.classList.add('border-slate-700/60');
            input.classList.remove('border-rose-500', 'focus:border-rose-500', 'focus:ring-rose-500');
        }
    }

    function clearFormErrors() {
        [
            errorLoginEmail, errorLoginPassword,
            errorRegisterName, errorRegisterEmail, errorRegisterPassword,
            errorTodoTitle
        ].forEach(errEl => hideError(errEl));
        if (loginGlobalError) loginGlobalError.classList.add('hidden');
    }

    const validateEmail = (email) => {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(String(email).toLowerCase());
    };

    // ----------------------------------------------------
    // 5. AUTHENTICATION LOGIC (LOGIN / REGISTER / LOGOUT)
    // ----------------------------------------------------

    if (formRegister) {
        formRegister.addEventListener('submit', (e) => {
            e.preventDefault();
            clearFormErrors();

            const name = registerName.value.trim();
            const email = registerEmail.value.trim();
            const password = registerPassword.value;
            let isValid = true;

            if (!name) {
                showError(errorRegisterName, 'O nome é obrigatório.');
                isValid = false;
            }

            if (!email) {
                showError(errorRegisterEmail, 'O e-mail é obrigatório.');
                isValid = false;
            } else if (!validateEmail(email)) {
                showError(errorRegisterEmail, 'Por favor, insira um e-mail válido.');
                isValid = false;
            }

            if (!password) {
                showError(errorRegisterPassword, 'A senha é obrigatória.');
                isValid = false;
            } else if (password.length < 6) {
                showError(errorRegisterPassword, 'A senha deve ter pelo menos 6 caracteres.');
                isValid = false;
            }

            if (!isValid) return;

            const users = db.getUsers();
            const emailExists = users.some(user => user.email.toLowerCase() === email.toLowerCase());

            if (emailExists) {
                showError(errorRegisterEmail, 'Este e-mail já está cadastrado.');
                return;
            }

            const newUser = { id: 'usr_' + Date.now(), name, email, password };
            users.push(newUser);
            db.setUsers(users);

            const sessionUser = { id: newUser.id, name: newUser.name, email: newUser.email };
            db.setCurrentUser(sessionUser);
            currentUser = sessionUser;

            formRegister.reset();
            initApp();
        });
    }

    if (formLogin) {
        formLogin.addEventListener('submit', (e) => {
            e.preventDefault();
            clearFormErrors();

            const email = loginEmail.value.trim();
            const password = loginPassword.value;
            let isValid = true;

            if (!email) {
                showError(errorLoginEmail, 'O e-mail é obrigatório.');
                isValid = false;
            } else if (!validateEmail(email)) {
                showError(errorLoginEmail, 'Por favor, insira um e-mail válido.');
                isValid = false;
            }

            if (!password) {
                showError(errorLoginPassword, 'A senha é obrigatória.');
                isValid = false;
            }

            if (!isValid) return;

            const users = db.getUsers();
            const user = users.find(u => u.email.toLowerCase() === email.toLowerCase());

            if (!user) {
                if (loginGlobalErrorMsg) loginGlobalErrorMsg.textContent = 'E-mail não cadastrado. Por favor, crie uma conta.';
                if (loginGlobalError) loginGlobalError.classList.remove('hidden');
                return;
            }

            if (user.password !== password) {
                if (loginGlobalErrorMsg) loginGlobalErrorMsg.textContent = 'Senha incorreta. Tente novamente.';
                if (loginGlobalError) loginGlobalError.classList.remove('hidden');
                return;
            }

            const sessionUser = { id: user.id, name: user.name, email: user.email };
            db.setCurrentUser(sessionUser);
            currentUser = sessionUser;

            formLogin.reset();
            initApp();
        });
    }

    if (btnLogout) {
        btnLogout.addEventListener('click', () => {
            db.clearCurrentUser();
            currentUser = null;
            formLogin.reset();
            formRegister.reset();
            clearFormErrors();
            initApp();
        });
    }

    // ----------------------------------------------------
    // 6. TODO CRUD LOGIC
    // ----------------------------------------------------

    /**
     * CORREÇÃO PROBLEMA 2: Captura o envio de nova tarefa, garantindo que
     * o título não contenha apenas espaços em branco após o trim(). Caso
     * contenha apenas espaços, impede o envio e exibe erro inline adequado.
     */
    if (formTodo) {
        formTodo.addEventListener('submit', (e) => {
            e.preventDefault();
            hideError(errorTodoTitle);

            const title = todoTitle.value.trim();
            const type = todoType.value;
            const description = todoDesc.value.trim();

            // Se o título estiver vazio após o trim (impede salvar só espaços)
            if (!title) {
                showError(errorTodoTitle, 'O título da tarefa não pode conter apenas espaços em branco.');
                return;
            }

            const todos = db.getTodos();
            const newTodo = {
                id: Date.now(),
                userId: currentUser.email,
                title,
                type,
                description,
                done: false
            };

            todos.push(newTodo);
            db.setTodos(todos);

            formTodo.reset();
            renderTodos();
        });
    }

    window.completeTodo = function(id) {
        const todos = db.getTodos();
        const updatedTodos = todos.map(todo => {
            if (todo.id === id && todo.userId === currentUser.email) {
                return { ...todo, done: true };
            }
            return todo;
        });
        db.setTodos(updatedTodos);
        renderTodos();
    };

    window.deleteTodo = function(id) {
        const todos = db.getTodos();
        const filtered = todos.filter(todo => !(todo.id === id && todo.userId === currentUser.email));
        db.setTodos(filtered);
        renderTodos();
    };

    function renderTodos() {
        if (!currentUser) return;

        const allTodos = db.getTodos();
        const userTodos = allTodos.filter(todo => todo.userId === currentUser.email);

        const total = userTodos.length;
        const completed = userTodos.filter(todo => todo.done).length;
        const pending = total - completed;

        if (statPending) statPending.textContent = pending;
        if (statCompleted) statCompleted.textContent = completed;

        let filteredTodos = userTodos;
        if (currentFilter === 'pending') {
            filteredTodos = userTodos.filter(todo => !todo.done);
        } else if (currentFilter === 'completed') {
            filteredTodos = userTodos.filter(todo => todo.done);
        }

        filteredTodos.sort((a, b) => {
            if (a.done !== b.done) return a.done ? 1 : -1;
            return b.id - a.id;
        });

        if (todoList) todoList.innerHTML = '';

        if (userTodos.length === 0) {
            if (emptyStateText) emptyStateText.textContent = "Nenhuma tarefa cadastrada ainda.";
            if (todoEmptyState) todoEmptyState.classList.remove('hidden');
            if (todoList) todoList.classList.add('hidden');
        } else if (filteredTodos.length === 0) {
            if (emptyStateText) emptyStateText.textContent = "Nenhuma tarefa sob este filtro.";
            if (todoEmptyState) todoEmptyState.classList.remove('hidden');
            if (todoList) todoList.classList.add('hidden');
        } else {
            if (todoEmptyState) todoEmptyState.classList.add('hidden');
            if (todoList) todoList.classList.remove('hidden');

            filteredTodos.forEach(todo => {
                const li = document.createElement('li');
                let badgeClass = '';
                
                if (todo.type === 'Trabalho') badgeClass = 'bg-blue-500/10 text-blue-400 border-blue-500/20';
                else if (todo.type === 'Pessoal') badgeClass = 'bg-purple-500/10 text-purple-400 border-purple-500/20';
                else if (todo.type === 'Estudos') badgeClass = 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';

                li.className = `group p-5 rounded-2xl border transition-all duration-500 flex flex-col md:flex-row md:items-center justify-between gap-4 ${
                    todo.done ? 'bg-slate-900/20 border-slate-800/50 opacity-50 shadow-none' : 'bg-slate-900/60 border-slate-800/80 hover:border-slate-700/60 hover:shadow-md'
                }`;

                const descHtml = todo.description ? `<p class="text-xs text-slate-400 mt-2 font-normal leading-relaxed break-words">${escapeHtml(todo.description)}</p>` : '';

                li.innerHTML = `
                    <div class="flex-grow">
                        <div class="flex flex-wrap items-center gap-2.5">
                            <span class="text-sm font-semibold tracking-tight break-all ${todo.done ? 'line-through text-slate-500' : 'text-slate-100'}">${escapeHtml(todo.title)}</span>
                            <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold border uppercase tracking-wider ${badgeClass}">${todo.type}</span>
                        </div>
                        ${descHtml}
                    </div>
                    <div class="flex items-center gap-2 shrink-0 self-end md:self-center">
                        ${!todo.done ? `
                            <button onclick="completeTodo(${todo.id})" class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500/10 hover:bg-emerald-500 text-emerald-400 hover:text-white border border-emerald-500/20 hover:border-emerald-500 transition-all duration-300 flex items-center gap-1.5 shadow-sm">
                                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"></path></svg>Concluir
                            </button>
                        ` : `
                            <span class="px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-800/40 text-slate-500 border border-slate-700/20 flex items-center gap-1.5 cursor-default">
                                <svg class="w-3.5 h-3.5 text-emerald-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"></path></svg>Concluída
                            </span>
                        `}
                        <button onclick="deleteTodo(${todo.id})" class="p-2 rounded-xl text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition-all duration-300" title="Excluir tarefa">
                            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
                        </button>
                    </div>
                `;
                if (todoList) todoList.appendChild(li);
            });
        }
    }

    /**
     * CORREÇÃO PROBLEMA 1: Aplica as classes CSS ativas corretas nos botões
     * de filtros de maneira dinâmica e limpa para evitar inconsistências visuais.
     */
    function setFilter(filter) {
        currentFilter = filter;
        
        [filterAll, filterPending, filterCompleted].forEach(btn => {
            if (btn) btn.className = 'px-3 py-1.5 text-xs font-semibold rounded-lg text-slate-400 hover:text-slate-200 transition duration-200';
        });

        if (filter === 'all' && filterAll) filterAll.className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-brand-500 text-white transition duration-200';
        else if (filter === 'pending' && filterPending) filterPending.className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-brand-500 text-white transition duration-200';
        else if (filter === 'completed' && filterCompleted) filterCompleted.className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-brand-500 text-white transition duration-200';

        renderTodos();
    }

    if (filterAll) filterAll.addEventListener('click', () => setFilter('all'));
    if (filterPending) filterPending.addEventListener('click', () => setFilter('pending'));
    if (filterCompleted) filterCompleted.addEventListener('click', () => setFilter('completed'));

    function escapeHtml(text) {
        const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
        return text.replace(/[&<>"']/g, function(m) { return map[m]; });
    }

    initApp();
});