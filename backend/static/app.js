// --- 1. DEFINE ALL COMPONENTS ---

const LandingPage = {
    template: `
    <div class="d-flex flex-column align-items-center justify-content-center vh-100 text-center">
        <h1 class="display-1 fw-bold">Fischel</h1>
        <p class="h4 mb-5">The Placement Simplification App</p>
        <div class="d-grid gap-3 col-md-4">
            <router-link to="/register/company" class="btn btn-outline-light btn-lg">Register as Company</router-link>
            <router-link to="/register/student" class="btn btn-outline-light btn-lg">Register as Student</router-link>
            <router-link to="/login" class="btn btn-primary btn-lg mt-2">Login</router-link>
        </div>
    </div>`
};

const Login = {
    data() { return { username: '', password: '', message: '', isError: false } },
    template: `
    <div class="d-flex align-items-center justify-content-center vh-100">
        <div class="card p-4 shadow" style="width: 400px;">
            <h3 class="text-center mb-4 text-white">Login to Fischel</h3>
            
            <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']" role="alert">
                {{ message }}
            </div>

            <form @submit.prevent="handleLogin">
                <div class="mb-3 text-white">
                    <label class="form-label">Username</label>
                    <input v-model="username" type="text" class="form-control bg-dark text-white border-secondary" required placeholder="Enter username">
                </div>
                <div class="mb-3 text-white">
                    <label class="form-label">Password</label>
                    <input v-model="password" type="password" class="form-control bg-dark text-white border-secondary" required placeholder="********">
                </div>
                <button class="btn btn-primary w-100 py-2 fw-bold">Login</button>
            </form>

            <div class="text-center mt-4">
                <p class="small mb-1 text-secondary text-white-50">Not yet registered?</p>
                <div class="d-flex justify-content-center gap-2">
                    <router-link to="/register/company" class="text-info small text-decoration-none fw-bold">Company Register</router-link>
                    <span class="text-white-50">|</span>
                    <router-link to="/register/student" class="text-info small text-decoration-none fw-bold">Student Register</router-link>
                </div>
            </div>
        </div>
    </div>`,
    methods: {
        async handleLogin() {
            try {
                const res = await fetch('/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username: this.username, password: this.password })
                });
                const data = await res.json();
                
                if (res.ok) {
                    localStorage.setItem('token', data.token);
                    localStorage.setItem('role', data.role);
                    this.$router.push('/' + data.role + '-dashboard'); // Role-based redirection
                } else { 
                    this.isError = true; 
                    this.message = data.message; 
                }
            } catch (e) { 
                this.isError = true; 
                this.message = "Server connection failed."; 
            }
        }
    }
};

const RegisterStudent = {
    data() { 
        return { 
            form: { 
                name: '', email: '', username: '', password: '', 
                course: '', department: '', graduation_year: 2026, 
                cgpa: 0, skills: '' 
            }, 
            message: '', isError: false 
        } 
    },
    template: `
    <div class="d-flex align-items-center justify-content-center vh-100 mt-5 pt-5 pb-5">
        <div class="card p-4 shadow" style="width: 550px;">
            <h3 class="text-center mb-4 text-white">Student Registration</h3>
            <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']">{{ message }}</div>
            <form @submit.prevent="handleRegister">
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Full Name</label><input v-model="form.name" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>Username</label><input v-model="form.username" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Email</label><input v-model="form.email" type="email" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>Password</label><input v-model="form.password" type="password" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Course</label><input v-model="form.course" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>Department</label><input v-model="form.department" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Graduation Year</label><input v-model="form.graduation_year" type="number" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>CGPA</label><input v-model="form.cgpa" type="number" step="0.01" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <div class="mb-2 text-white"><label>Skills</label><input v-model="form.skills" class="form-control bg-dark text-white border-secondary" placeholder="e.g. Python, SQL, VueJS" required></div>
                <button class="btn btn-primary w-100 mt-3">Register Student</button>
            </form>
            <p class="mt-3 text-center small text-white-50">Already registered? <router-link to="/login" class="text-info">Login here</router-link></p>
        </div>
    </div>`,
    methods: {
        async handleRegister() {
            try {
                const res = await fetch('/auth/register/student', { 
                    method: 'POST', 
                    headers: { 'Content-Type': 'application/json' }, 
                    body: JSON.stringify(this.form) 
                });
                const data = await res.json();
                if (res.ok) { 
                    this.isError = false; 
                    this.message = data.message; 
                    setTimeout(() => this.$router.push('/login'), 2000); 
                } else { 
                    this.isError = true; 
                    this.message = data.message; 
                }
            } catch (e) {
                this.isError = true;
                this.message = "Registration failed. Check server connection.";
            }
        }
    }
};

const RegisterCompany = {
    data() { return { form: { name: '', email: '', username: '', password: '', industry: '', location: '' }, message: '', isError: false } },
    template: `
    <div class="d-flex align-items-center justify-content-center vh-100">
        <div class="card p-4 shadow" style="width: 450px;">
            <h3 class="text-center mb-4 text-white">Company Registration</h3>
            <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']">{{ message }}</div>
            <form @submit.prevent="handleRegister">
                <div class="mb-2 text-white"><label>Company Name</label><input v-model="form.name" class="form-control bg-dark text-white border-secondary" required></div>
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Username</label><input v-model="form.username" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>Email</label><input v-model="form.email" type="email" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <div class="mb-2 text-white"><label>Password</label><input v-model="form.password" type="password" class="form-control bg-dark text-white border-secondary" required></div>
                <div class="row">
                    <div class="col-md-6 mb-2 text-white"><label>Industry</label><input v-model="form.industry" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="col-md-6 mb-2 text-white"><label>Location</label><input v-model="form.location" class="form-control bg-dark text-white border-secondary" required></div>
                </div>
                <button class="btn btn-primary w-100 mt-3">Register Company</button>
            </form>
            <p class="mt-3 text-center small text-white-50">Already registered? <router-link to="/login" class="text-info">Login here</router-link></p>
        </div>
    </div>`,
    methods: {
        async handleRegister() {
            const res = await fetch('/auth/register/company', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.form) });
            const data = await res.json();
            if (res.ok) { this.isError = false; this.message = data.message; setTimeout(() => this.$router.push('/login'), 3000); }
            else { this.isError = true; this.message = data.message; }
        }
    }
};

const AdminDashboard = {
    data() {
        return {
            searchQuery: '',
            stats: { total_students: 0, total_companies: 0, total_drives: 0, total_applications: 0 },
            companies: { pending: [], approved: [], blacklisted: [] },
            drives: { pending: [], approved: [], blacklisted: [] },
            students: [],
            currentView: 'default'
        }
    },
    computed: {
        // Real-time filtering logic
        filteredStudents() {
            return this.students.filter(s => 
                s.name.toLowerCase().includes(this.searchQuery.toLowerCase()) || 
                s.email.toLowerCase().includes(this.searchQuery.toLowerCase())
            );
        },
        filterList() {
            return (list) => list.filter(c => 
                c.name.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
                c.industry.toLowerCase().includes(this.searchQuery.toLowerCase())
            );
        },
        isDashboard() { return true; } 
    },
    template: `
    <div class="container-fluid pt-5 text-white">
        <div class="position-absolute top-0 end-0 p-3" style="z-index: 1050;">
            <button @click="logout" class="btn btn-danger btn-sm px-4 fw-bold shadow">Logout</button>
        </div>

        <div v-if="currentView === 'default'" class="text-center vh-100 d-flex flex-column justify-content-center">
            <h1 class="display-3 fw-bold mb-4">Welcome Admin!</h1>
            <div class="d-flex justify-content-center gap-4 bg-dark p-3 rounded border border-secondary mb-5 shadow mx-auto">
                <span>Students: <strong>{{ stats.total_students }}</strong></span> |
                <span>Companies: <strong>{{ stats.total_companies }}</strong></span> |
                <span>Drives: <strong>{{ stats.total_drives }}</strong></span> |
                <span>Applications: <strong>{{ stats.total_applications }}</strong></span>
            </div>
            <div class="d-grid gap-3 d-md-flex justify-content-center">
                <button @click="loadCompanies" class="btn btn-outline-info px-4">Manage Companies</button>
                <button @click="loadDrives" class="btn btn-outline-info px-4">Manage Placement Drives</button>
                <button @click="loadStudents" class="btn btn-outline-info px-4">Manage Students</button>
                <button @click="currentView = 'apps'" class="btn btn-outline-info px-4">Manage Applications</button>
            </div>
        </div>

        <div v-if="currentView === 'companies'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>Manage Companies</h2>
                <div class="d-flex gap-2">
                    <input v-model="searchQuery" class="form-control form-control-sm bg-dark text-white border-secondary shadow-sm" placeholder="Search name or industry..." style="width: 250px;">
                    <button @click="currentView = 'default'; searchQuery=''" class="btn btn-secondary btn-sm">Back</button>
                </div>
            </div>

            <h5 class="text-warning mb-2">List 1: Pending Approvals</h5>
            <table class="table table-dark table-sm border-secondary mb-5">
                <thead><tr><th>Name</th><th>Industry</th><th>Location</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="c in filterList(companies.pending)" :key="c.id">
                        <td>{{c.name}}</td><td>{{c.industry}}</td><td>{{c.location}}</td>
                        <td>
                            <button @click="companyAction(c.id, 'approve')" class="btn btn-success btn-sm me-1">Approve</button>
                            <button @click="companyAction(c.id, 'reject')" class="btn btn-danger btn-sm">Reject</button>
                        </td>
                    </tr>
                    <tr v-if="filterList(companies.pending).length === 0"><td colspan="4" class="text-center text-muted">No pending companies</td></tr>
                </tbody>
            </table>

            <h5 class="text-success mb-2">List 2: Approved Companies</h5>
            <table class="table table-dark table-sm border-secondary mb-5">
                <thead><tr><th>Name</th><th>Industry</th><th>Drives</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="c in filterList(companies.approved)" :key="c.id">
                        <td>{{c.name}}</td><td>{{c.industry}}</td><td>{{c.drive_count}}</td>
                        <td><button @click="companyAction(c.id, 'blacklist')" class="btn btn-warning btn-sm">Blacklist</button></td>
                    </tr>
                </tbody>
            </table>

            <h5 class="text-danger mb-2">List 3: Blacklisted Companies</h5>
            <table class="table table-dark table-sm border-secondary">
                <thead><tr><th>Name</th><th>Email</th><th>Industry</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="c in filterList(companies.blacklisted)" :key="c.id">
                        <td>{{c.name}}</td><td>{{c.email}}</td><td>{{c.industry}}</td>
                        <td><button @click="companyAction(c.id, 'activate')" class="btn btn-outline-success btn-sm">Restore</button></td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div v-if="currentView === 'students'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>Manage Students</h2>
                <div class="d-flex gap-2">
                    <input v-model="searchQuery" class="form-control form-control-sm bg-dark text-white border-secondary shadow-sm" placeholder="Search name or email..." style="width: 250px;">
                    <button @click="currentView = 'default'; searchQuery=''" class="btn btn-secondary btn-sm">Back</button>
                </div>
            </div>
            <table class="table table-dark border-secondary">
                <thead><tr><th>Name</th><th>Email</th><th>Course</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="s in filteredStudents" :key="s.id">
                        <td>{{s.name}}</td><td>{{s.email}}</td><td>{{s.course}}</td>
                        <td><span :class="s.active ? 'text-success' : 'text-danger'">{{ s.active ? 'Active' : 'Blacklisted' }}</span></td>
                        <td>
                            <button v-if="s.active" @click="studentAction(s.id, 'blacklist')" class="btn btn-warning btn-sm">Blacklist</button>
                            <button v-else @click="studentAction(s.id, 'activate')" class="btn btn-success btn-sm">Restore</button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div v-if="['drives', 'apps'].includes(currentView)" class="p-4 mt-4 text-center">
            <div class="d-flex justify-content-between mb-4">
                <h2>{{ currentView === 'drives' ? 'Placement Drives' : 'Manage Applications' }}</h2>
                <button @click="currentView = 'default'" class="btn btn-secondary btn-sm">Back</button>
            </div>
            <p class="text-white-50 h5 mt-5">Features coming soon in Milestone 4.</p>
        </div>
    </div>`,
    methods: {
        async fetchStats() { const res = await fetch('/admin/stats'); this.stats = await res.json(); },
        async loadCompanies() { const res = await fetch('/admin/companies'); this.companies = await res.json(); this.currentView = 'companies'; },
        async loadDrives() { this.currentView = 'drives'; }, 
        async loadStudents() { const res = await fetch('/admin/students'); this.students = await res.json(); this.currentView = 'students'; },
        async companyAction(id, action) { await fetch('/admin/company/action/' + id, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ action }) }); this.loadCompanies(); this.fetchStats(); },
        async studentAction(id, action) { await fetch('/admin/student/action/' + id, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ action }) }); this.loadStudents(); },
        logout() { localStorage.clear(); this.$router.push('/login'); }
    },
    mounted() { this.fetchStats(); }
};

// --- 2. ROUTER SETUP ---

// --- ROUTER & APP SETUP ---

const routes = [
    { path: '/', component: LandingPage },
    { path: '/login', component: Login },
    { path: '/register/student', component: RegisterStudent },
    { path: '/register/company', component: RegisterCompany },
    { path: '/admin-dashboard', component: AdminDashboard },
    { path: '/company-dashboard', component: { template: '<div class="text-white p-5"><h1>Company Dashboard</h1></div>' } },
    { path: '/student-dashboard', component: { template: '<div class="text-white p-5"><h1>Student Dashboard</h1></div>' } }
];

const router = VueRouter.createRouter({ history: VueRouter.createWebHashHistory(), routes });

const app = Vue.createApp({
    data() { return { showAbout: false } },
    computed: {
        isDashboard() {
            // Returns true if the current path contains "dashboard"
            return this.$route.path.includes('dashboard');
        }
    }
});
app.use(router);
app.mount('#app');




