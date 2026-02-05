// Agentic Workflow Builder - Frontend JavaScript

const API_BASE_URL = 'http://localhost:8000';

// State
let state = {
    steps: [],
    currentWorkflowId: null,
    workflows: [],
    runs: [],
    currentTab: 'builder',
    isExecuting: false,
    config: {
        models: ['kimi-k2p5', 'kimi-k2-instruct-0905'],
        criteriaTypes: [
            { value: 'contains', label: 'Contains Text' },
            { value: 'regex', label: 'Regex Match' },
            { value: 'json', label: 'Valid JSON' },
            { value: 'llm_judge', label: 'LLM Judge' }
        ]
    }
};

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    await checkConnection();
    await loadWorkflows();
    addStep(); // Start with one step
    renderSteps();
});

// API Functions
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            const error = await response.text();
            throw new Error(error);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

async function checkConnection() {
    try {
        const info = await apiRequest('/api/info');
        state.config.models = info.models;
        state.config.criteriaTypes = info.criteria_types;
        updateConnectionStatus(true);
    } catch (error) {
        updateConnectionStatus(false);
    }
}

function updateConnectionStatus(connected) {
    const status = document.getElementById('connectionStatus');
    if (connected) {
        status.textContent = '● Connected';
        status.className = 'connection-status';
    } else {
        status.textContent = '● Disconnected';
        status.className = 'connection-status disconnected';
    }
}

// Tab Management
function showTab(tab) {
    state.currentTab = tab;
    
    document.getElementById('builderTab').style.display = tab === 'builder' ? 'block' : 'none';
    document.getElementById('runsTab').style.display = tab === 'runs' ? 'block' : 'none';
    
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.getElementById(`tab-${tab}`).classList.add('active');
    
    if (tab === 'runs') {
        loadRuns();
    }
}

// Step Management
function addStep() {
    const stepId = Date.now();
    state.steps.push({
        id: stepId,
        order: state.steps.length + 1,
        model: state.config.models[0],
        prompt: '',
        completion_type: 'contains',
        completion_value: '',
        max_retries: 3
    });
    renderSteps();
}

function removeStep(stepId) {
    state.steps = state.steps.filter(s => s.id !== stepId);
    // Reorder remaining steps
    state.steps.forEach((step, index) => {
        step.order = index + 1;
    });
    renderSteps();
}

function updateStep(stepId, field, value) {
    const step = state.steps.find(s => s.id === stepId);
    if (step) {
        step[field] = value;
    }
}

function moveStep(stepId, direction) {
    const index = state.steps.findIndex(s => s.id === stepId);
    if (direction === 'up' && index > 0) {
        [state.steps[index], state.steps[index - 1]] = [state.steps[index - 1], state.steps[index]];
    } else if (direction === 'down' && index < state.steps.length - 1) {
        [state.steps[index], state.steps[index + 1]] = [state.steps[index + 1], state.steps[index]];
    }
    // Update order numbers
    state.steps.forEach((step, i) => {
        step.order = i + 1;
    });
    renderSteps();
}

function renderSteps() {
    const container = document.getElementById('stepsContainer');
    
    if (state.steps.length === 0) {
        container.innerHTML = '<div class="empty-state">No steps added. Click "Add Step" to begin.</div>';
        return;
    }
    
    container.innerHTML = state.steps.map((step, index) => `
        <div class="card step-card" data-step-id="${step.id}">
            <div class="step-header">
                <div class="step-title">
                    <span class="step-number">${index + 1}</span>
                    <span>Step ${index + 1}</span>
                </div>
                <div class="step-actions">
                    <button class="btn btn-icon" onclick="moveStep(${step.id}, 'up')" ${index === 0 ? 'disabled' : ''}>
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7"/>
                        </svg>
                    </button>
                    <button class="btn btn-icon" onclick="moveStep(${step.id}, 'down')" ${index === state.steps.length - 1 ? 'disabled' : ''}>
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
                        </svg>
                    </button>
                    <button class="btn btn-icon btn-danger" onclick="removeStep(${step.id})">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                        </svg>
                    </button>
                </div>
            </div>
            <div class="step-body">
                <div class="step-grid">
                    <div class="form-group">
                        <label class="form-label">Model</label>
                        <select class="form-select" onchange="updateStep(${step.id}, 'model', this.value)">
                            ${state.config.models.map(m => `<option value="${m}" ${step.model === m ? 'selected' : ''}>${m}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Max Retries</label>
                        <input type="number" class="form-input" value="${step.max_retries}" min="0" max="10"
                            onchange="updateStep(${step.id}, 'max_retries', parseInt(this.value))">
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">Prompt</label>
                    <textarea class="form-textarea" rows="4" 
                        placeholder="Enter your prompt here...&#10;&#10;Use {{PREVIOUS_OUTPUT}} to reference the previous step's output."
                        onchange="updateStep(${step.id}, 'prompt', this.value)">${step.prompt}</textarea>
                </div>
                <div class="step-grid">
                    <div class="form-group">
                        <label class="form-label">Completion Criteria</label>
                        <select class="form-select" onchange="updateStep(${step.id}, 'completion_type', this.value); renderSteps();">
                            ${state.config.criteriaTypes.map(c => `<option value="${c.value}" ${step.completion_type === c.value ? 'selected' : ''}>${c.label}</option>`).join('')}
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">Criteria Value</label>
                        <input type="text" class="form-input" value="${step.completion_value || ''}"
                            placeholder="${step.completion_type === 'json' ? 'No value needed' : 'e.g., SUCCESS or regex pattern'}"
                            onchange="updateStep(${step.id}, 'completion_value', this.value)"
                            ${step.completion_type === 'json' ? 'disabled' : ''}>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

// Workflow Management
async function saveWorkflow() {
    const name = document.getElementById('workflowName').value || 'Untitled Workflow';
    
    if (state.steps.length === 0) {
        showToast('Add at least one step to save', 'warning');
        return;
    }
    
    const workflowData = {
        name: name,
        steps: state.steps.map((s, i) => ({
            order: i + 1,
            model: s.model,
            prompt: s.prompt,
            completion_type: s.completion_type,
            completion_value: s.completion_value || '',
            max_retries: s.max_retries
        }))
    };
    
    try {
        let workflow;
        if (state.currentWorkflowId) {
            workflow = await apiRequest(`/workflows/${state.currentWorkflowId}`, {
                method: 'PUT',
                body: JSON.stringify(workflowData)
            });
        } else {
            workflow = await apiRequest('/workflows', {
                method: 'POST',
                body: JSON.stringify(workflowData)
            });
        }
        
        state.currentWorkflowId = workflow.id;
        showToast('Workflow saved successfully!', 'success');
        await loadWorkflows();
    } catch (error) {
        showToast('Failed to save workflow: ' + error.message, 'error');
    }
}

async function loadWorkflows() {
    try {
        state.workflows = await apiRequest('/workflows');
    } catch (error) {
        console.error('Failed to load workflows:', error);
        state.workflows = [];
    }
}

function showLoadModal() {
    const container = document.getElementById('savedWorkflows');
    
    if (state.workflows.length === 0) {
        container.innerHTML = '<div class="empty-state">No saved workflows</div>';
    } else {
        container.innerHTML = state.workflows.map(w => `
            <div class="run-item" onclick="loadWorkflow(${w.id})">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong>${w.name}</strong>
                        <div style="font-size: 0.75rem; color: var(--text-secondary);">
                            ${w.step_count} steps • ${new Date(w.created_at).toLocaleDateString()}
                        </div>
                    </div>
                    <button class="btn btn-icon btn-danger" onclick="event.stopPropagation(); deleteWorkflow(${w.id})">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                        </svg>
                    </button>
                </div>
            </div>
        `).join('');
    }
    
    document.getElementById('loadModal').classList.add('active');
}

async function loadWorkflow(workflowId) {
    try {
        const workflow = await apiRequest(`/workflows/${workflowId}`);
        
        state.currentWorkflowId = workflow.id;
        document.getElementById('workflowName').value = workflow.name;
        
        state.steps = workflow.steps.map(s => ({
            id: s.id,
            order: s.order,
            model: s.model,
            prompt: s.prompt,
            completion_type: s.completion_type,
            completion_value: s.completion_value,
            max_retries: s.max_retries
        }));
        
        renderSteps();
        closeModal('loadModal');
        showToast('Workflow loaded!', 'success');
    } catch (error) {
        showToast('Failed to load workflow: ' + error.message, 'error');
    }
}

async function deleteWorkflow(workflowId) {
    if (!confirm('Are you sure you want to delete this workflow?')) return;
    
    try {
        await apiRequest(`/workflows/${workflowId}`, { method: 'DELETE' });
        await loadWorkflows();
        showLoadModal();
        
        if (state.currentWorkflowId === workflowId) {
            state.currentWorkflowId = null;
            document.getElementById('workflowName').value = '';
        }
        
        showToast('Workflow deleted', 'success');
    } catch (error) {
        showToast('Failed to delete workflow: ' + error.message, 'error');
    }
}

// Workflow Execution
async function runWorkflow() {
    if (state.isExecuting) return;
    
    if (state.steps.length === 0) {
        showToast('Add at least one step to run', 'warning');
        return;
    }
    
    // Save workflow first if not saved
    if (!state.currentWorkflowId) {
        await saveWorkflow();
    }
    
    if (!state.currentWorkflowId) {
        showToast('Failed to save workflow before running', 'error');
        return;
    }
    
    state.isExecuting = true;
    showExecutionModal();
    
    try {
        const run = await apiRequest(`/workflows/${state.currentWorkflowId}/run`, {
            method: 'POST'
        });
        
        displayRunResult(run);
    } catch (error) {
        showToast('Execution failed: ' + error.message, 'error');
        updateExecutionStatus('failed');
    } finally {
        state.isExecuting = false;
    }
}

function showExecutionModal() {
    document.getElementById('executionModal').classList.add('active');
    document.getElementById('executionStatus').textContent = 'Running';
    document.getElementById('executionStatus').className = 'status-badge running';
    document.getElementById('executionLogs').innerHTML = '<div class="log-entry info">[Starting] Workflow execution initiated...</div>';
    
    // Initialize step status display
    const stepsContainer = document.getElementById('executionSteps');
    stepsContainer.innerHTML = state.steps.map((step, i) => `
        <div class="step-status pending" id="exec-step-${i}">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <circle cx="12" cy="12" r="10" stroke-width="2"/>
                </svg>
                <span style="font-weight: 500;">Step ${i + 1}</span>
            </div>
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">${step.model}</div>
        </div>
    `).join('');
}

function displayRunResult(run) {
    // Update overall status
    updateExecutionStatus(run.status);
    
    // Update step statuses
    run.step_runs.forEach((stepRun, i) => {
        updateStepStatus(i, stepRun.status, stepRun.retries);
        
        // Add logs
        const logs = JSON.parse(stepRun.logs || '[]');
        logs.forEach(log => {
            addExecutionLog(log.message, log.type);
        });
    });
    
    // Add click handlers to view responses
    run.step_runs.forEach((stepRun, i) => {
        const stepEl = document.getElementById(`exec-step-${i}`);
        if (stepEl) {
            stepEl.onclick = () => showStepResponse(stepRun, i);
        }
    });
}

function updateExecutionStatus(status) {
    const statusEl = document.getElementById('executionStatus');
    statusEl.textContent = status.charAt(0).toUpperCase() + status.slice(1);
    statusEl.className = `status-badge ${status}`;
}

function updateStepStatus(stepIndex, status, retries = 0) {
    const stepEl = document.getElementById(`exec-step-${stepIndex}`);
    if (!stepEl) return;
    
    stepEl.className = `step-status ${status}`;
    
    const icons = {
        pending: '<circle cx="12" cy="12" r="10" stroke-width="2"/>',
        running: '<path d="M12 2v4m0 12v4m10-10h-4M6 12H2m15.07-7.07l-2.83 2.83M9.76 14.24l-2.83 2.83m0-10.14l2.83 2.83m4.48 4.48l2.83 2.83"/>',
        retrying: '<path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>',
        passed: '<path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>',
        failed: '<path d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"/>'
    };
    
    stepEl.innerHTML = `
        <div style="display: flex; align-items: center; gap: 0.5rem;">
            <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                ${icons[status] || icons.pending}
            </svg>
            <span style="font-weight: 500;">Step ${stepIndex + 1}</span>
            ${retries > 0 ? `<span style="font-size: 0.75rem; color: var(--yellow-500);">(${retries} retries)</span>` : ''}
        </div>
        <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">${state.steps[stepIndex]?.model || ''}</div>
    `;
}

function addExecutionLog(message, type = 'info') {
    const logsContainer = document.getElementById('executionLogs');
    const timestamp = new Date().toLocaleTimeString();
    logsContainer.innerHTML += `<div class="log-entry ${type}"><span class="log-timestamp">[${timestamp}]</span> ${message}</div>`;
    logsContainer.scrollTop = logsContainer.scrollHeight;
}

function showStepResponse(stepRun, stepIndex) {
    document.getElementById('responseModalTitle').textContent = `Step ${stepIndex + 1} Response`;
    document.getElementById('responseModalContent').textContent = stepRun.llm_response || 'No response available';
    document.getElementById('responseModal').classList.add('active');
}

// Runs History
async function loadRuns() {
    try {
        state.runs = await apiRequest('/runs');
        renderRuns();
    } catch (error) {
        console.error('Failed to load runs:', error);
        state.runs = [];
        renderRuns();
    }
}

function renderRuns() {
    const container = document.getElementById('runsContainer');
    
    if (state.runs.length === 0) {
        container.innerHTML = '<div class="empty-state">No execution history</div>';
        return;
    }
    
    container.innerHTML = state.runs.map(run => `
        <div class="run-item" onclick="viewRun(${run.id})">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span class="run-status-dot ${run.status}"></span>
                    <strong>${run.workflow_name}</strong>
                </div>
                <span style="font-size: 0.75rem; color: var(--text-secondary);">
                    ${new Date(run.started_at).toLocaleString()}
                </span>
            </div>
            <div style="margin-top: 0.5rem; font-size: 0.75rem; color: var(--text-secondary);">
                ${run.total_steps} steps • ${run.passed_steps} passed • ${run.failed_steps} failed
            </div>
        </div>
    `).join('');
}

async function viewRun(runId) {
    try {
        const run = await apiRequest(`/runs/${runId}`);
        
        // Show execution modal with run data
        document.getElementById('executionModal').classList.add('active');
        displayRunResult(run);
    } catch (error) {
        showToast('Failed to load run details: ' + error.message, 'error');
    }
}

// Modal Management
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function showApiSettings() {
    document.getElementById('apiSettingsModal').classList.add('active');
}

// Toast Notifications
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => toast.remove(), 3000);
}

// New Workflow
function newWorkflow() {
    state.currentWorkflowId = null;
    state.steps = [];
    document.getElementById('workflowName').value = '';
    addStep();
    renderSteps();
    showToast('New workflow created', 'info');
}
