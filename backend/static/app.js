// --- 1. DEFINE ALL COMPONENTS ---

const LandingPage = {
    template: `
    <div class="d-flex flex-column align-items-center justify-content-center vh-100 text-center">
        <h1 class="display-1 fw-bold">Fischel</h1>
        <p class="h4 mb-5">The Placement Simplification App</p>
        <div class="d-grid gap-3 col-md-4">
            <router-link to="/register/company" class="btn btn-outline-light btn-lg">Register as Company</router-link>
            <router-link to="/register/student" class="btn btn-outline-light btn-lg">Register as Student</router-link>
            <router-link to="/login" class="btn btn-primary btn-lg mt-2 fw-bold">Login</router-link>
        </div>
    </div>`
};

const Login = {
    data() { return { username: '', password: '', message: '', isError: false } },
    template: `
    <div class="d-flex align-items-center justify-content-center vh-100">
        <div class="card p-4 shadow" style="width: 400px;">
            <h3 class="text-center mb-4 text-white">Login to Fischel</h3>
            <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']" role="alert">{{ message }}</div>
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
                    this.$router.push('/' + data.role + '-dashboard');
                } else { this.isError = true; this.message = data.message; }
            } catch (e) { this.isError = true; this.message = "Server connection failed."; }
        }
    }
};

const RegisterStudent = {
    data() { return { form: { name: '', email: '', username: '', password: '', course: '', department: '', graduation_year: 2026, cgpa: 0, skills: '' }, message: '', isError: false } },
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
                <button class="btn btn-primary w-100 mt-3 fw-bold">Register Student</button>
            </form>
            <p class="mt-3 text-center small text-white-50">Already registered? <router-link to="/login" class="text-info">Login here</router-link></p>
        </div>
    </div>`,
    methods: {
        async handleRegister() {
            try {
                const res = await fetch('/auth/register/student', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(this.form) });
                const data = await res.json();
                if (res.ok) { this.isError = false; this.message = data.message; setTimeout(() => this.$router.push('/login'), 2000); }
                else { this.isError = true; this.message = data.message; }
            } catch (e) { this.isError = true; this.message = "Registration failed."; }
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
                <button class="btn btn-primary w-100 mt-3 fw-bold">Register Company</button>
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
        filteredStudents() {
            return this.students.filter(s => s.name.toLowerCase().includes(this.searchQuery.toLowerCase()) || s.email.toLowerCase().includes(this.searchQuery.toLowerCase()));
        },
        filterList() {
            return (list) => {
                if (!list) return [];
                const query = this.searchQuery.toLowerCase();
                return list.filter(item => {
                    const textToSearch = (item.name || item.title || item.company_name || '').toLowerCase();
                    return textToSearch.includes(query);
                });
            };
        }
    },
    template: `
    <div class="container-fluid pt-5 text-white">
        <div class="position-absolute top-0 end-0 p-3" style="z-index: 1050;"><button @click="logout" class="btn btn-danger btn-sm px-4 fw-bold shadow">Logout</button></div>

        <div v-if="currentView === 'default'" class="text-center vh-100 d-flex flex-column justify-content-center">
            <h1 class="display-3 fw-bold mb-4">Welcome Admin!</h1>
            <div class="d-flex justify-content-center gap-4 bg-dark p-3 rounded border border-secondary mb-5 shadow mx-auto">
                <span>Students: <strong>{{ stats.total_students }}</strong></span> | <span>Companies: <strong>{{ stats.total_companies }}</strong></span> |
                <span>Drives: <strong>{{ stats.total_drives }}</strong></span> | <span>Applications: <strong>{{ stats.total_applications }}</strong></span>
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
                    <input v-model="searchQuery" class="form-control form-control-sm bg-dark text-white border-secondary shadow-sm" placeholder="Search..." style="width: 250px;">
                    <button @click="currentView = 'default'; searchQuery=''" class="btn btn-secondary btn-sm">Back</button>
                </div>
            </div>
            <h5 class="text-warning mb-2">List 1: Pending Approvals</h5>
            <table class="table table-dark table-sm border-secondary mb-5">
                <thead><tr><th>Name</th><th>Industry</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="c in filterList(companies.pending)" :key="c.id">
                        <td>{{c.name}}</td><td>{{c.industry}}</td>
                        <td><button @click="companyAction(c.id, 'approve')" class="btn btn-success btn-sm me-1">Approve</button> <button @click="companyAction(c.id, 'reject')" class="btn btn-danger btn-sm">Reject</button></td>
                    </tr>
                </tbody>
            </table>
            <h5 class="text-success mb-2">List 2: Approved Companies</h5>
            <table class="table table-dark table-sm border-secondary mb-5">
                <thead><tr><th>Name</th><th>Industry</th><th>Drives</th><th>Action</th></tr></thead>
                <tbody><tr v-for="c in filterList(companies.approved)" :key="c.id"><td>{{c.name}}</td><td>{{c.industry}}</td><td>{{c.drive_count}}</td><td><button @click="companyAction(c.id, 'blacklist')" class="btn btn-warning btn-sm">Blacklist</button></td></tr></tbody>
            </table>
        </div>

        <div v-if="currentView === 'students'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>Manage Students</h2>
                <div class="d-flex gap-2">
                    <input v-model="searchQuery" class="form-control form-control-sm bg-dark text-white border-secondary shadow-sm" placeholder="Search students..." style="width: 250px;">
                    <button @click="currentView = 'default'; searchQuery=''" class="btn btn-secondary btn-sm">Back</button>
                </div>
            </div>
            <table class="table table-dark border-secondary">
                <thead><tr><th>Name</th><th>Email</th><th>Course</th><th>Status</th><th>Action</th></tr></thead>
                <tbody><tr v-for="s in filteredStudents" :key="s.id"><td>{{s.name}}</td><td>{{s.email}}</td><td>{{s.course}}</td><td><span :class="s.active ? 'text-success' : 'text-danger'">{{ s.active ? 'Active' : 'Blacklisted' }}</span></td><td><button v-if="s.active" @click="studentAction(s.id, 'blacklist')" class="btn btn-warning btn-sm">Blacklist</button><button v-else @click="studentAction(s.id, 'activate')" class="btn btn-success btn-sm">Restore</button></td></tr></tbody>
            </table>
        </div>

        <div v-if="currentView === 'drives'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>Manage Placement Drives</h2>
                <div class="d-flex gap-2">
                    <input v-model="searchQuery" class="form-control form-control-sm bg-dark text-white border-secondary shadow-sm" placeholder="Search..." style="width: 250px;">
                    <button @click="currentView = 'default'; searchQuery=''" class="btn btn-secondary btn-sm">Back</button>
                </div>
            </div>
            <h5 class="text-warning mb-2">List 1: Pending Drives</h5>
            <table class="table table-dark table-sm border-secondary mb-5">
                <thead><tr><th>Company</th><th>Job Title</th><th>Salary</th><th>Action</th></tr></thead>
                <tbody>
                    <tr v-for="d in filterList(drives.pending)" :key="d.id">
                        <td>{{d.company_name}}</td><td>{{d.title}}</td><td>{{d.salary}} LPA</td>
                        <td><button @click="driveAction(d.id, 'approve')" class="btn btn-success btn-sm me-1">Approve</button> <button @click="driveAction(d.id, 'reject')" class="btn btn-danger btn-sm">Reject</button></td>
                    </tr>
                </tbody>
            </table>
            <h5 class="text-success mb-2">List 2: Approved & Active Drives</h5>
            <table class="table table-dark table-sm border-secondary">
                <thead><tr><th>Company</th><th>Title</th><th>Deadline</th><th>Status</th></tr></thead>
                <tbody><tr v-for="d in filterList(drives.approved)" :key="d.id"><td>{{d.company_name}}</td><td>{{d.title}}</td><td>{{d.deadline}}</td><td><span class="badge bg-success">Approved</span></td></tr></tbody>
            </table>
        </div>
    </div>`,
    methods: {
        async fetchStats() { const res = await fetch('/admin/stats'); this.stats = await res.json(); },
        async loadCompanies() { const res = await fetch('/admin/companies'); this.companies = await res.json(); this.currentView = 'companies'; },
        async loadDrives() { const res = await fetch('/admin/drives'); this.drives = await res.json(); this.currentView = 'drives'; },
        async loadStudents() { const res = await fetch('/admin/students'); this.students = await res.json(); this.currentView = 'students'; },
        async companyAction(id, action) { await fetch('/admin/company/action/' + id, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ action }) }); this.loadCompanies(); this.fetchStats(); },
        async driveAction(id, action) { await fetch('/admin/drive/action/' + id, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ action }) }); this.loadDrives(); this.fetchStats(); },
        async studentAction(id, action) { await fetch('/admin/student/action/' + id, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ action }) }); this.loadStudents(); },
        logout() { localStorage.clear(); this.$router.push('/login'); }
    },
    mounted() { this.fetchStats(); }
};

const CompanyDashboard = {
    data() {
        return {
            company: { name: '', status: '', id: null },
            stats: { job_postings: 0, applications: 0, shortlisted: 0, placed: 0 },
            drives: [],
            newDrive: { title: '', salary: '', cgpa_requirement: 0, experience: 0, skills: '', deadline: '', description: '' },
            currentView: 'default', message: '', isError: false
        }
    },
    template: `
    <div class="container-fluid pt-5 text-white">
        <div class="position-absolute top-0 end-0 p-3" style="z-index: 1050;"><button @click="logout" class="btn btn-danger btn-sm px-4 fw-bold shadow">Logout</button></div>

        <div v-if="company.status === 'pending'" class="text-center vh-100 d-flex flex-column justify-content-center">
            <div class="card p-5 mx-auto border-warning shadow-lg" style="max-width: 600px;">
                <h2 class="text-warning">Registration Pending</h2>
                <p class="mt-3">Your account is currently under review by the University Admin. Please check back later.</p>
                <div class="spinner-border text-warning mt-3 mx-auto" role="status"></div>
            </div>
        </div>

        <div v-else-if="company.status === 'approved'" class="px-4">
            <div v-if="currentView === 'default'" class="text-center vh-100 d-flex flex-column justify-content-center">
                <h1 class="display-3 fw-bold mb-4">Welcome {{ company.name }}!</h1>
                <div class="d-flex justify-content-center gap-4 bg-dark p-3 rounded border border-secondary mb-5 shadow mx-auto">
                    <span>Job Postings: <strong>{{ stats.job_postings }}</strong></span> |
                    <span>Applications: <strong>{{ stats.applications }}</strong></span> |
                    <span>Shortlisted: <strong>{{ stats.shortlisted }}</strong></span> |
                    <span>Placed: <strong>{{ stats.placed }}</strong></span>
                </div>
                <div class="d-flex justify-content-center gap-3">
                    <button @click="loadMyDrives" class="btn btn-outline-info px-4">Manage Job Postings</button>
                    <button @click="currentView = 'post'" class="btn btn-outline-info px-4">Post Placement Drive</button>
                </div>
            </div>

            <div v-if="currentView === 'post'" class="card p-4 shadow mx-auto mt-5" style="max-width: 800px;">
                <div class="d-flex justify-content-between mb-4"><h3>Post a Placement Drive</h3><button @click="currentView = 'default'" class="btn btn-sm btn-secondary">Back</button></div>
                <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']">{{ message }}</div>
                <form @submit.prevent="handlePostDrive">
                    <div class="row">
                        <div class="col-md-6 mb-3"><label>Job Title</label><input v-model="newDrive.title" class="form-control bg-dark text-white border-secondary" required></div>
                        <div class="col-md-6 mb-3"><label>Salary (LPA)</label><input v-model="newDrive.salary" type="number" class="form-control bg-dark text-white border-secondary" required></div>
                    </div>
                    <div class="row">
                        <div class="col-md-6 mb-3"><label>Min CGPA</label><input v-model="newDrive.cgpa_requirement" type="number" step="0.1" class="form-control bg-dark text-white border-secondary" required></div>
                        <div class="col-md-6 mb-3"><label>Exp. Required (Yrs)</label><input v-model="newDrive.experience" type="number" class="form-control bg-dark text-white border-secondary" required></div>
                    </div>
                    <div class="mb-3"><label>Skills (Comma separated)</label><input v-model="newDrive.skills" class="form-control bg-dark text-white border-secondary" placeholder="e.g. Python, Flask, SQL" required></div>
                    <div class="mb-3"><label>Deadline</label><input v-model="newDrive.deadline" type="date" class="form-control bg-dark text-white border-secondary" required></div>
                    <div class="mb-3"><label>Job Description</label><textarea v-model="newDrive.description" class="form-control bg-dark text-white border-secondary" rows="3"></textarea></div>
                    <button class="btn btn-primary w-100 fw-bold shadow">Post Job Posting</button>
                </form>
            </div>

            <div v-if="currentView === 'manage'" class="p-4 mt-4">
                <div class="d-flex justify-content-between mb-4"><h2>Job Posting History</h2><button @click="currentView = 'default'" class="btn btn-secondary btn-sm">Back</button></div>
                <table class="table table-dark table-hover border-secondary">
                    <thead><tr><th>Title</th><th>Deadline</th><th>Status</th><th>Action</th></tr></thead>
                    <tbody>
                        <tr v-for="d in drives" :key="d.id">
                            <td>{{ d.title }}</td><td>{{ d.deadline }}</td>
                            <td><span :class="['badge', d.status === 'approved' ? 'bg-success' : 'bg-warning']">{{ d.status }}</span></td>
                            <td><button class="btn btn-info btn-sm">View Details</button></td>
                        </tr>
                        <tr v-if="drives.length === 0"><td colspan="4" class="text-center text-muted p-4">You haven't posted any drives yet.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>`,
    methods: {
        async fetchDashboard() {
    try {
        const token = localStorage.getItem('token');
        if (!token) throw new Error("No token found");
        
        const payload = JSON.parse(atob(token.split('.')[1]));
        const userId = payload.sub || payload.user_id; 

        const res = await fetch('/company/dashboard-data/' + userId);
        const data = await res.json();
        
        this.company = { name: data.name, status: data.status, id: data.company_id };
        this.stats = data.stats;
        
        if (this.company.status === 'approved') {
            const driveRes = await fetch('/company/my-drives/' + this.company.id);
            if (!driveRes.ok) {
                console.warn("Could not fetch drives, but keeping dashboard open.");
                return; // Stop here but DON'T log out
            }
            this.drives = await driveRes.json();
        }
    } catch (e) { 
        console.error("Dashboard Critical Error:", e);
        // this.logout(); // COMMENT THIS OUT temporarily while debugging
    }
},
        async handlePostDrive() {
            const res = await fetch('/company/create-drive', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...this.newDrive, company_id: this.company.id })
            });
            const data = await res.json();
            if (res.ok) {
                this.isError = false; this.message = data.message;
                this.newDrive = { title: '', salary: '', cgpa_requirement: 0, experience: 0, skills: '', deadline: '', description: '' };
                setTimeout(() => { this.message = ''; this.currentView = 'default'; this.fetchDashboard(); }, 2000);
            } else { this.isError = true; this.message = data.message; }
        },
        async loadMyDrives() {
    try {
        const res = await fetch('/company/my-drives/' + this.company.id);
        if (!res.ok) {
            console.error("Failed to fetch drives from server");
            return;
        }
        this.drives = await res.json();
        
        // This is what actually makes the screen change!
        this.currentView = 'manage'; 
    } catch (e) {
        console.error("Manage Postings Error:", e);
    }
},
        logout() { localStorage.clear(); this.$router.push('/login'); }
    },
    mounted() { this.fetchDashboard(); }
};

const StudentDashboard = {
    data() {
        return {
            student: { name: '', id: null, stats: { active_drives: 0, applied_jobs: 0 }, profile: {} },
            drives: [],
            applications: [],
            currentView: 'default', // 'default', 'browse', 'status', 'profile'
            message: '',
            isError: false
        }
    },
    template: `
    <div class="container-fluid pt-5 text-white">
        <div class="position-absolute top-0 end-0 p-3" style="z-index: 1050;">
            <button @click="logout" class="btn btn-danger btn-sm px-4 fw-bold shadow">Logout</button>
        </div>

        <div v-if="currentView === 'default'" class="text-center vh-100 d-flex flex-column justify-content-center">
            <h1 class="display-3 fw-bold mb-4">Welcome {{ student.name }}!</h1>
            
            <div class="d-flex justify-content-center gap-4 bg-dark p-3 rounded border border-secondary mb-5 shadow mx-auto">
                <span>Active Job Postings: <strong>{{ student.stats.active_drives }}</strong></span> |
                <span>Jobs Applied: <strong>{{ student.stats.applied_jobs }}</strong></span>
            </div>

            <div class="d-flex justify-content-center gap-3">
                <button @click="loadAllDrives" class="btn btn-outline-info px-4">View All Placement Drives</button>
                <button @click="loadApplicationStatus" class="btn btn-outline-info px-4">View Application Status</button>
                <button @click="currentView = 'profile'" class="btn btn-outline-info px-4">Update Profile</button>
            </div>
        </div>

        <div v-if="currentView === 'browse'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>Placement Drives</h2>
                <button @click="currentView = 'default'" class="btn btn-secondary btn-sm">Back</button>
            </div>
            <table class="table table-dark table-hover border-secondary">
                <thead>
                    <tr><th>Company</th><th>Job Title</th><th>Salary</th><th>Status</th><th>Action</th></tr>
                </thead>
                <tbody>
                    <tr v-for="d in drives" :key="d.id">
                        <td>{{ d.company_name }}</td>
                        <td>{{ d.title }}</td>
                        <td>{{ d.salary }} LPA</td>
                        <td>
                            <span :class="['badge', d.status === 'approved' ? 'bg-success' : 'bg-danger']">
                                {{ d.status === 'approved' ? 'Active' : 'Closed' }}
                            </span>
                        </td>
                        <td>
                            <button v-if="d.status === 'approved'" @click="apply(d.id)" class="btn btn-primary btn-sm">Apply Now</button>
                            <span v-else class="text-muted small">Closed</span>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div v-if="currentView === 'status'" class="p-4 mt-4">
            <div class="d-flex justify-content-between mb-4">
                <h2>My Applications</h2>
                <button @click="currentView = 'default'" class="btn btn-secondary btn-sm">Back</button>
            </div>
            <table class="table table-dark border-secondary">
                <thead>
                    <tr><th>Job Posting</th><th>Company</th><th>Status</th><th>Details</th></tr>
                </thead>
                <tbody>
                    <tr v-for="a in applications" :key="a.id">
                        <td>{{ a.job_title }}</td>
                        <td>{{ a.company_name }}</td>
                        <td><span class="badge bg-info">{{ a.status }}</span></td>
                        <td>
                            <div v-if="a.status === 'rejected' && a.feedback" class="small text-warning">Feedback: {{ a.feedback }}</div>
                            <div v-if="a.status === 'interview scheduled'" class="small text-info">Schedule: {{ a.interview_schedule }}</div>
                            <div v-if="a.status === 'offered' || a.status === 'placed'">
                                <button class="btn btn-success btn-sm me-1">Download Document</button>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div v-if="currentView === 'profile'" class="card p-4 shadow mx-auto mt-5" style="max-width: 600px;">
            <div class="d-flex justify-content-between mb-4">
                <h3>Update Your Profile</h3>
                <button @click="currentView = 'default'" class="btn btn-sm btn-secondary">Back</button>
            </div>
            <div v-if="message" :class="['alert', isError ? 'alert-danger' : 'alert-success']">{{ message }}</div>
            <form @submit.prevent="updateProfile">
                <div class="mb-3"><label>Course</label><input v-model="student.profile.course" class="form-control bg-dark text-white border-secondary"></div>
                <div class="mb-3"><label>Department</label><input v-model="student.profile.department" class="form-control bg-dark text-white border-secondary"></div>
                <div class="mb-3"><label>CGPA</label><input v-model="student.profile.cgpa" type="number" step="0.01" class="form-control bg-dark text-white border-secondary"></div>
                <div class="mb-3"><label>Skills</label><input v-model="student.profile.skills" class="form-control bg-dark text-white border-secondary"></div>
                <button class="btn btn-primary w-100 fw-bold">Save Changes</button>
            </form>
        </div>
    </div>`,
    methods: {
        async fetchDashboard() {
            const token = localStorage.getItem('token');
            const payload = JSON.parse(atob(token.split('.')[1]));
            const userId = payload.sub || payload.user_id;
            const res = await fetch('/student/dashboard-data/' + userId);
            const data = await res.json();
            this.student = data;
        },
        async loadAllDrives() {
            const res = await fetch('/admin/drives');
            const data = await res.json();
            this.drives = [...data.approved]; // Only show active/approved drives
            this.currentView = 'browse';
        },
        async loadApplicationStatus() {
            const res = await fetch('/student/my-applications/' + this.student.student_id);
            this.applications = await res.json();
            this.currentView = 'status';
        },
        async apply(driveId) {
            const res = await fetch('/student/apply/' + driveId, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ student_id: this.student.student_id })
            });
            const data = await res.json();
            alert(data.message);
            this.fetchDashboard(); // Refresh stats
        },
        async updateProfile() {
            const res = await fetch('/student/update-profile/' + this.student.student_id, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(this.student.profile)
            });
            if (res.ok) { this.message = "Profile updated!"; setTimeout(() => this.message = '', 2000); }
        },
        logout() { localStorage.clear(); this.$router.push('/login'); }
    },
    mounted() { this.fetchDashboard(); }
};

// --- 2. ROUTER & APP SETUP ---

const routes = [
    { path: '/', component: LandingPage },
    { path: '/login', component: Login },
    { path: '/register/student', component: RegisterStudent },
    { path: '/register/company', component: RegisterCompany },
    { path: '/admin-dashboard', component: AdminDashboard },
    { path: '/company-dashboard', component: CompanyDashboard },
    { path: '/student-dashboard', component: StudentDashboard }
];

const router = VueRouter.createRouter({ history: VueRouter.createWebHashHistory(), routes });
const app = Vue.createApp({
    data() { return { showAbout: false } },
    computed: { isDashboard() { return this.$route.path.includes('dashboard'); } }
});
app.use(router);
app.mount('#app');