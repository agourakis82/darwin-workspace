// DARWIN Browser Extension - Popup Script

const DEFAULT_API_URL = 'https://api.agourakis.med.br/api/v1';

// Load settings
chrome.storage.sync.get(['apiUrl'], (result) => {
    document.getElementById('apiUrl').value = result.apiUrl || DEFAULT_API_URL;
});

// Save settings
document.getElementById('saveSettings').addEventListener('click', () => {
    const apiUrl = document.getElementById('apiUrl').value;
    chrome.storage.sync.set({ apiUrl }, () => {
        showStatus('Settings saved!', 'success');
    });
});

// Save selection from page
document.getElementById('saveSelection').addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    chrome.tabs.sendMessage(tab.id, { action: 'getSelection' }, async (response) => {
        if (response && response.text) {
            await saveToMemory(response.text);
        } else {
            showStatus('No text selected', 'error');
        }
    });
});

// Search memory
document.getElementById('executeSearch').addEventListener('click', async () => {
    const query = document.getElementById('searchQuery').value;
    if (!query) {
        showStatus('Enter a search query', 'error');
        return;
    }
    
    await searchMemory(query);
});

// Save to DARWIN
async function saveToMemory(content) {
    showStatus('Saving...', 'info');
    
    const apiUrl = await getApiUrl();
    
    try {
        const response = await fetch(`${apiUrl}/memory/save`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content,
                title: `Saved from Claude.ai - ${new Date().toLocaleString()}`,
                domain: 'general',
                platform: 'browser_extension',
                tags: ['claude', 'browser']
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showStatus(`✅ Saved: ${data.conversation_id}`, 'success');
        } else {
            showStatus(`❌ Error: ${data.detail || 'Failed'}`, 'error');
        }
    } catch (error) {
        showStatus(`❌ Connection error: ${error.message}`, 'error');
    }
}

// Search DARWIN
async function searchMemory(query) {
    showStatus('Searching...', 'info');
    
    const apiUrl = await getApiUrl();
    
    try {
        const response = await fetch(`${apiUrl}/memory/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                query,
                top_k: 5
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showStatus(`Found ${data.total_results} result(s)`, 'success');
            
            // Inject results into page
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            chrome.tabs.sendMessage(tab.id, { 
                action: 'showResults', 
                results: data.results 
            });
        } else {
            showStatus(`❌ Error: ${data.detail || 'Failed'}`, 'error');
        }
    } catch (error) {
        showStatus(`❌ Connection error: ${error.message}`, 'error');
    }
}

// Get API URL from storage
async function getApiUrl() {
    return new Promise((resolve) => {
        chrome.storage.sync.get(['apiUrl'], (result) => {
            resolve(result.apiUrl || DEFAULT_API_URL);
        });
    });
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = message;
    statusDiv.className = `status ${type}`;
}

