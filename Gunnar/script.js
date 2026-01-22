// Store items and inventory
let items = [];
let inventory = {};
let selectedItems = {};
let roadmapItems = [];

// Load from localStorage
window.addEventListener('DOMContentLoaded', () => {
    const savedItems = localStorage.getItem('aocItems');
    if (savedItems) {
        items = JSON.parse(savedItems);
    }
    
    const savedInventory = localStorage.getItem('aocInventory');
    if (savedInventory) {
        inventory = JSON.parse(savedInventory);
    }
    
    const savedRoadmap = localStorage.getItem('aocRoadmap');
    if (savedRoadmap) {
        roadmapItems = JSON.parse(savedRoadmap);
    }
    
    setupTabListeners();
    setupItemFormListeners();
    populateRoadmapDropdown();
    renderRoadmap();
    renderCalculator();
});

// Tab functionality
function setupTabListeners() {
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            
            document.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
            
            button.classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');
            
            if (tabName === 'calculator') {
                renderCalculator();
            } else if (tabName === 'items') {
                populateRoadmapDropdown();
                renderRoadmap();
            }
        });
    });
}

// Roadmap functionality
function populateRoadmapDropdown() {
    const dropdown = document.getElementById('roadmap-select');
    if (!dropdown) return;
    
    dropdown.innerHTML = '<option value="">-- Choose an item --</option>';
    
    items.forEach(item => {
        const option = document.createElement('option');
        option.value = item.id;
        option.textContent = item.name;
        dropdown.appendChild(option);
    });
}

document.getElementById('add-to-roadmap-btn')?.addEventListener('click', () => {
    const dropdown = document.getElementById('roadmap-select');
    const selectedId = parseInt(dropdown.value);
    
    if (!selectedId) {
        alert('Please select an item to add to your roadmap');
        return;
    }
    
    // Check if already in roadmap
    if (roadmapItems.includes(selectedId)) {
        alert('This item is already in your roadmap');
        return;
    }
    
    roadmapItems.push(selectedId);
    saveRoadmap();
    renderRoadmap();
    dropdown.value = '';
});

function renderRoadmap() {
    const container = document.getElementById('roadmap-items-container');
    
    if (roadmapItems.length === 0) {
        container.innerHTML = '<p class="empty-message">No items in your roadmap yet. Add items above to get started!</p>';
        return;
    }
    
    const roadmapRecipes = roadmapItems.map(id => items.find(item => item.id === id)).filter(item => item);
    
    container.innerHTML = roadmapRecipes.map(item => `
        <div class="item-card">
            <div class="item-header">
                <span class="item-name">${item.name}</span>
                <button class="delete-btn" onclick="removeFromRoadmap(${item.id})">Remove</button>
            </div>
            <div class="item-materials">
                ${item.materials.map(mat => {
                    const have = inventory[mat.name] || 0;
                    const needed = mat.quantity - have;
                    const statusClass = needed <= 0 ? 'complete' : 'positive';
                    return `
                        <div class="material-row">
                            <span class="material-name-display">${mat.name}</span>
                            <span class="material-qty-display">${mat.quantity}</span>
                            <span class="material-status ${statusClass}">${needed <= 0 ? '✓ Complete' : `Need ${needed}`}</span>
                        </div>
                    `;
                }).join('')}
            </div>
        </div>
    `).join('');
}

window.removeFromRoadmap = function(id) {
    roadmapItems = roadmapItems.filter(itemId => itemId !== id);
    saveRoadmap();
    renderRoadmap();
};

// Calculator functionality
let selectedCalculatorItems = [];

function renderCalculator() {
    const container = document.getElementById('recipe-checkboxes');
    
    if (!container) return;
    
    if (items.length === 0) {
        container.innerHTML = '<p class="empty-message">No recipes available</p>';
        return;
    }
    
    // Populate checkboxes with recipes
    container.innerHTML = items.map(item => `
        <div class="recipe-checkbox-item">
            <input type="checkbox" id="calc-item-${item.id}" value="${item.id}" ${selectedCalculatorItems.includes(item.id) ? 'checked' : ''}>
            <label for="calc-item-${item.id}">${item.name}</label>
        </div>
    `).join('');
    
    // Add change listeners
    container.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
        checkbox.addEventListener('change', handleCalculatorSelection);
    });
}

// Handle calculator item selection
function handleCalculatorSelection(event) {
    const itemId = parseInt(event.target.value);
    
    if (event.target.checked) {
        if (!selectedCalculatorItems.includes(itemId)) {
            selectedCalculatorItems.push(itemId);
        }
    } else {
        selectedCalculatorItems = selectedCalculatorItems.filter(id => id !== itemId);
    }
    
    displayCombinedMaterials();
}

function displayCombinedMaterials() {
    const container = document.getElementById('selected-recipe-materials');
    
    if (selectedCalculatorItems.length === 0) {
        container.innerHTML = '<p class="empty-message">Select items above to see combined materials</p>';
        return;
    }
    
    let html = '';
    
    // Display each selected item separately
    selectedCalculatorItems.forEach(itemId => {
        const item = items.find(i => i.id === itemId);
        if (!item) return;
        
        html += `<div class="item-section">`;
        html += `<h3 style="color: #ff2d55; margin-bottom: 10px;">${item.name}</h3>`;
        html += '<div class="material-calculator-row header">';
        html += '<div>Material</div>';
        html += '<div>Required</div>';
        html += '<div>You Have</div>';
        html += '<div>Still Need</div>';
        html += '</div>';
        
        item.materials.forEach(material => {
            const have = inventory[material.name] || 0;
            const needed = Math.max(0, material.quantity - have);
            const statusClass = needed === 0 ? 'complete' : (have > material.quantity ? 'excess' : 'positive');
            
            html += '<div class="material-calculator-row">';
            html += `<div class="material-calc-name">${material.name}</div>`;
            html += `<div class="material-calc-required">${material.quantity}</div>`;
            html += `<div class="material-calc-have"><input type="number" min="0" value="${have}" data-material="${material.name}" onchange="updateMaterialInventoryMulti(this)"></div>`;
            html += `<div class="material-calc-needed ${statusClass}">${needed === 0 ? '✓' : needed}</div>`;
            html += '</div>';
        });
        
        html += '</div>';
    });
    
    // Calculate and display totals
    if (selectedCalculatorItems.length > 1) {
        const combinedMaterials = {};
        
        selectedCalculatorItems.forEach(itemId => {
            const item = items.find(i => i.id === itemId);
            if (!item) return;
            
            item.materials.forEach(material => {
                if (combinedMaterials[material.name]) {
                    combinedMaterials[material.name] += material.quantity;
                } else {
                    combinedMaterials[material.name] = material.quantity;
                }
            });
        });
        
        html += '<div class="total-section">';
        html += '<h3 style="color: #ff2d55; margin-bottom: 10px; margin-top: 30px; padding-top: 20px; border-top: 2px solid #c41e3a;">TOTAL - All Selected Items</h3>';
        html += '<div class="material-calculator-row header">';
        html += '<div>Material</div>';
        html += '<div>Required</div>';
        html += '<div>You Have</div>';
        html += '<div>Still Need</div>';
        html += '</div>';
        
        Object.entries(combinedMaterials).sort((a, b) => a[0].localeCompare(b[0])).forEach(([materialName, totalRequired]) => {
            const have = inventory[materialName] || 0;
            const needed = Math.max(0, totalRequired - have);
            const statusClass = needed === 0 ? 'complete' : (have > totalRequired ? 'excess' : 'positive');
            
            html += '<div class="material-calculator-row total-row">';
            html += `<div class="material-calc-name" style="font-weight: bold;">${materialName}</div>`;
            html += `<div class="material-calc-required" style="font-weight: bold;">${totalRequired}</div>`;
            html += `<div class="material-calc-have" style="font-weight: bold;">${have}</div>`;
            html += `<div class="material-calc-needed ${statusClass}" style="font-weight: bold;">${needed === 0 ? '✓' : needed}</div>`;
            html += '</div>';
        });
        
        html += '</div>';
    }
    
    container.innerHTML = html;
}

function displayRecipeMaterials(recipe) {
    const container = document.getElementById('selected-recipe-materials');
    
    let html = '<div class="material-calculator-row header">';
    html += '<div>Material</div>';
    html += '<div>Required</div>';
    html += '<div>You Have</div>';
    html += '<div>Still Need</div>';
    html += '</div>';
    
    recipe.materials.forEach(material => {
        const have = inventory[material.name] || 0;
        const needed = Math.max(0, material.quantity - have);
        const statusClass = needed === 0 ? 'complete' : (have > material.quantity ? 'excess' : 'positive');
        
        html += '<div class="material-calculator-row">';
        html += `<div class="material-calc-name">${material.name}</div>`;
        html += `<div class="material-calc-required">${material.quantity}</div>`;
        html += `<div class="material-calc-have"><input type="number" min="0" value="${have}" data-material="${material.name}" onchange="updateMaterialInventory(this, '${recipe.id}')"></div>`;
        html += `<div class="material-calc-needed ${statusClass}" id="needed-${material.name.replace(/[^a-zA-Z0-9]/g, '_')}">${needed === 0 ? '✓' : needed}</div>`;
        html += '</div>';
    });
    
    container.innerHTML = html;
}

window.updateMaterialInventory = function(input, recipeId) {
    const materialName = input.dataset.material;
    const amount = parseInt(input.value) || 0;
    
    // Update inventory
    inventory[materialName] = amount;
    saveInventory();
    
    // Recalculate and update the "Still Need" column
    const recipe = items.find(item => item.id === parseInt(recipeId));
    if (!recipe) return;
    
    const material = recipe.materials.find(m => m.name === materialName);
    if (!material) return;
    
    const needed = Math.max(0, material.quantity - amount);
    const needElement = document.getElementById(`needed-${materialName.replace(/[^a-zA-Z0-9]/g, '_')}`);
    
    if (needElement) {
        needElement.textContent = needed === 0 ? '✓' : needed;
        needElement.className = 'material-calc-needed ' + (needed === 0 ? 'complete' : (amount > material.quantity ? 'excess' : 'positive'));
    }
}

window.updateMaterialInventoryMulti = function(input) {
    const materialName = input.dataset.material;
    const amount = parseInt(input.value) || 0;
    
    // Update inventory
    inventory[materialName] = amount;
    saveInventory();
    
    // Refresh the combined materials display
    displayCombinedMaterials();
    
    // Also refresh roadmap to show updated status
    renderRoadmap();
}

// Setup listeners for item form
function setupItemFormListeners() {
    // Add material button
    const addMaterialBtn = document.getElementById('add-material-btn');
    if (addMaterialBtn) {
        addMaterialBtn.addEventListener('click', (e) => {
            e.preventDefault();
            const materialsList = document.getElementById('materials-list');
            const newMaterial = document.createElement('div');
            newMaterial.className = 'material-input';
            newMaterial.innerHTML = `
                <input type="text" class="material-name" placeholder="Material name">
                <input type="number" class="material-qty" min="1" value="1" placeholder="Qty">
                <button class="btn-remove" onclick="removeMaterial(this)">×</button>
            `;
            materialsList.appendChild(newMaterial);
            console.log('Material row added');
        });
    }
    
    // Save recipe button
    const addItemBtn = document.getElementById('add-item-btn');
    if (addItemBtn) {
        addItemBtn.addEventListener('click', (e) => {
            e.preventDefault();
            const itemName = document.getElementById('item-name').value.trim();
            
            if (!itemName) {
                alert('Please enter an item name');
                return;
            }
            
            const materialInputs = document.querySelectorAll('#materials-list .material-input');
            const materials = [];
            
            materialInputs.forEach(input => {
                const name = input.querySelector('.material-name').value.trim();
                const qty = parseInt(input.querySelector('.material-qty').value) || 1;
                
                if (name) {
                    materials.push({ name, quantity: qty });
                }
            });
            
            if (materials.length === 0) {
                alert('Please add at least one material');
                return;
            }
            
            // Add new item
            const newItem = {
                id: Date.now(),
                name: itemName,
                materials: materials
            };
            
            items.push(newItem);
            saveItems();
            populateRoadmapDropdown();
            renderCalculator();
            
            // Clear form
            document.getElementById('item-name').value = '';
            const firstMaterialInput = document.querySelector('#materials-list .material-input');
            if (firstMaterialInput) {
                firstMaterialInput.querySelector('.material-name').value = '';
                firstMaterialInput.querySelector('.material-qty').value = '1';
            }
            
            // Remove extra material inputs
            const allMaterialInputs = document.querySelectorAll('#materials-list .material-input');
            allMaterialInputs.forEach((input, index) => {
                if (index > 0) input.remove();
            });
            
            alert(`${itemName} added successfully!`);
        });
    }
}

window.removeMaterial = function(button) {
    const materialInputs = document.querySelectorAll('#materials-list .material-input');
    if (materialInputs.length > 1) {
        button.closest('.material-input').remove();
    } else {
        alert('You must have at least one material');
    }
}

function saveItems() {
    localStorage.setItem('aocItems', JSON.stringify(items));
}

function saveInventory() {
    localStorage.setItem('aocInventory', JSON.stringify(inventory));
}

function saveRoadmap() {
    localStorage.setItem('aocRoadmap', JSON.stringify(roadmapItems));
}

// Import functionality
document.getElementById('import-btn')?.addEventListener('click', () => {
    const importText = document.getElementById('import-text').value;
    const result = parseAndImportRecipes(importText);
    displayImportResult(result);
});

document.getElementById('load-sample-btn')?.addEventListener('click', () => {
    const sampleData = `Sandbastion Cuirass
Sandsquall essence	31
Sandbastion Emblem	25
copper plating	93
lithium ingot epic	2
daystrider leather	8
Slate Armor mold(epic)	3

Sandsquall Greatsword
Sandsquall essence	25
Sandbastion Emblem	20
copper plating	75
lithium ingot epic	2
daystrider leather	6
Greatsword Blade mold(epic)	2`;
    
    document.getElementById('import-text').value = sampleData;
    const result = parseAndImportRecipes(sampleData);
    displayImportResult(result);
});

function parseAndImportRecipes(text) {
    if (!text.trim()) {
        return { success: false, message: 'Please enter recipe data to import.' };
    }

    const lines = text.split('\n').map(line => line.trim()).filter(line => line);
    const newItems = [];
    let currentItem = null;
    let imported = 0;
    let errors = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        if (line.includes('\t')) {
            const parts = line.split('\t');
            if (parts.length >= 2 && currentItem) {
                const materialName = parts[0].trim();
                const quantity = parseInt(parts[1].trim());
                
                if (materialName && !isNaN(quantity) && quantity > 0) {
                    currentItem.materials.push({
                        name: materialName,
                        quantity: quantity
                    });
                }
            }
        } else {
            if (currentItem && currentItem.materials.length > 0) {
                newItems.push(currentItem);
                imported++;
            } else if (currentItem) {
                errors.push(`Item "${currentItem.name}" has no materials and was skipped.`);
            }
            
            currentItem = {
                id: Date.now() + i,
                name: line,
                materials: []
            };
        }
    }
    
    if (currentItem && currentItem.materials.length > 0) {
        newItems.push(currentItem);
        imported++;
    } else if (currentItem) {
        errors.push(`Item "${currentItem.name}" has no materials and was skipped.`);
    }

    if (newItems.length === 0) {
        return { success: false, message: 'No valid recipes found. Please check the format.' };
    }

    items.push(...newItems);
    saveItems();
    populateRoadmapDropdown();
    renderCalculator();

    let message = `Successfully imported ${imported} recipe${imported !== 1 ? 's' : ''}!`;
    if (errors.length > 0) {
        message += `\n\nWarnings:\n${errors.join('\n')}`;
    }

    return { success: true, message: message, count: imported };
}

function displayImportResult(result) {
    const resultDiv = document.getElementById('import-result');
    resultDiv.className = 'import-result show';
    
    if (result.success) {
        resultDiv.innerHTML = `<p class="import-success">${result.message.replace(/\n/g, '<br>')}</p>`;
        setTimeout(() => {
            document.getElementById('import-text').value = '';
        }, 500);
    } else {
        resultDiv.innerHTML = `<p class="import-error">${result.message}</p>`;
    }
}

// Auto-import from CSV file
function autoImportFromCSV() {
    const recipeData = [
        { name: 'Sunfire Dawnflare Great sword', materials: [{ name: 'Dried Ashe board', quantity: 25 }, { name: 'Copper ingot', quantity: 74 }, { name: "Sword's Final touches", quantity: 60 }]},
        { name: 'Sunfire Stonebind long bow', materials: [{ name: 'Dried Ashe board', quantity: 40 }, { name: 'Daffodil Prepared Yardage', quantity: 22 }, { name: 'longbows Final Touches', quantity: 60 }]},
        { name: 'Ars Incantaris (art of spell craft)', materials: [{ name: 'Dried Weeping Willow Board', quantity: 4 }, { name: 'Dried Oak Board', quantity: 100 }, { name: 'Carphin Embelem', quantity: 15 }, { name: "Book's Final touches", quantity: 50 }, { name: 'Lumadon Powder', quantity: 1 }]},
        { name: 'Mirageborn Sandwrought Great Mace', materials: [{ name: "Mace's Final Touches", quantity: 35 }, { name: 'Sandsquall Essense', quantity: 45 }, { name: 'Copper ingot', quantity: 200 }, { name: 'Lithium fragments', quantity: 2 }, { name: 'Joshua Tree Timber', quantity: 7 }]},
        { name: 'Sandbastion Cuirass', materials: [{ name: 'Sandsquall essence', quantity: 31 }, { name: 'Sandbastion Emblem', quantity: 25 }, { name: 'copper plating', quantity: 93 }, { name: 'lithium ingot(epic)', quantity: 2 }, { name: 'daystrider leather', quantity: 8 }, { name: 'Slate Armor mold(epic)', quantity: 3 }]},
        { name: 'Sandbastion Leggings', materials: [{ name: 'Sandsquall essence', quantity: 31 }, { name: 'Sandbastion Emblem', quantity: 25 }, { name: 'copper plating', quantity: 93 }, { name: 'lithium ingot(epic)', quantity: 2 }, { name: 'daystrider leather', quantity: 8 }, { name: 'Slate Armor mold(epic)', quantity: 3 }]},
        { name: 'Sandbastion Gauntlets', materials: [{ name: 'Sandsquall essence', quantity: 25 }, { name: 'Sandbastion Emblem', quantity: 22 }, { name: 'copper plating', quantity: 70 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 7 }, { name: 'Slate Armor mold(epic)', quantity: 2 }]},
        { name: 'Sandbastion Bracers', materials: [{ name: 'Sandsquall essence', quantity: 22 }, { name: 'Sandbastion Emblem', quantity: 17 }, { name: 'copper plating', quantity: 70 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 5 }, { name: 'Slate Armor mold(epic)', quantity: 2 }]},
        { name: 'Sandbastion Tassets', materials: [{ name: 'Sandsquall essence', quantity: 11 }, { name: 'Sandbastion Emblem', quantity: 7 }, { name: 'copper plating', quantity: 35 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 3 }, { name: 'Slate Armor mold(epic)', quantity: 1 }]},
        { name: 'Sandbastion Helm', materials: [{ name: 'Sandsquall essence', quantity: 40 }, { name: 'Sandbastion Emblem', quantity: 25 }, { name: 'copper plating', quantity: 80 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 7 }, { name: 'Slate Armor mold(epic)', quantity: 3 }]},
        { name: 'Sandbastion Boots', materials: [{ name: 'Sandsquall essence', quantity: 25 }, { name: 'Sandbastion Emblem', quantity: 22 }, { name: 'copper plating', quantity: 70 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 7 }, { name: 'Slate Armor mold(epic)', quantity: 2 }]},
        { name: 'Sandbastion Shoulders', materials: [{ name: 'Sandsquall essence', quantity: 40 }, { name: 'Sandbastion Emblem', quantity: 25 }, { name: 'copper plating', quantity: 80 }, { name: 'lithium ingot(epic)', quantity: 1 }, { name: 'daystrider leather', quantity: 7 }, { name: 'Slate Armor mold(epic)', quantity: 3 }]},
        { name: 'Cognoscente Chest', materials: [{ name: 'Riverland Ess', quantity: 36 }, { name: 'Carphin emblems', quantity: 29 }, { name: 'Daff. Yardages', quantity: 75 }, { name: 'Spindlehemp', quantity: 5 }, { name: 'Skinwalker leather', quantity: 13 }, { name: 'Raven Tanned Hide', quantity: 27 }]},
        { name: 'Cognoscente Hood', materials: [{ name: 'Riverland Ess', quantity: 31 }, { name: 'Carphin emblems', quantity: 21 }, { name: 'Daff. Yardages', quantity: 53 }, { name: 'Spindlehemp(legendary)', quantity: 4 }, { name: 'Skinwalker leather', quantity: 10 }, { name: 'Raven Tanned Hide', quantity: 23 }]},
        { name: 'Cognoscente Shoulders', materials: [{ name: 'Riverland Ess', quantity: 21 }, { name: 'Carphin emblems', quantity: 18 }, { name: 'Daff. Yardages', quantity: 64 }, { name: 'Spindlehemp(legendary)', quantity: 4 }, { name: 'Skinwalker leather', quantity: 12 }, { name: 'Raven Tanned Hide', quantity: 27 }]},
        { name: 'GravePlate Gauntlets', materials: [{ name: 'Zinc armor plating', quantity: 23 }, { name: 'Volcanic Armor mold', quantity: 6 }]},
        { name: 'Graveplate Faulds', materials: [{ name: 'Zinc armor plating', quantity: 11 }, { name: 'Volcanic Armor mold', quantity: 4 }]},
        { name: 'Graveplate Bracers', materials: [{ name: 'Zinc armor plating', quantity: 19 }, { name: 'Volcanic Armor mold', quantity: 5 }]},
        { name: 'Graveplate Boots', materials: [{ name: 'Zinc armor plating', quantity: 23 }, { name: 'Volcanic Armor mold', quantity: 6 }]},
        { name: 'Graveplate Shoulders', materials: [{ name: 'Zinc armor plating', quantity: 23 }, { name: 'Volcanic Armor mold', quantity: 5 }]},
        { name: 'GravePlate Chest', materials: [{ name: 'Zinc armor plating', quantity: 30 }, { name: 'Volcanic Armor mold', quantity: 9 }]},
        { name: 'GravePlate Pants', materials: [{ name: 'Zinc armor plating', quantity: 30 }, { name: 'Volcanic Armor mold', quantity: 9 }]},
        { name: 'GravePlate Helm', materials: [{ name: 'Zinc armor plating', quantity: 27 }, { name: 'Volcanic Armor mold', quantity: 5 }]},
        { name: 'Bloomwarden Chest', materials: [{ name: 'Snowdrop bolt', quantity: 61 }, { name: 'spindlehemp', quantity: 1 }, { name: 'otter leather', quantity: 4 }, { name: 'steel bloom emblems', quantity: 10 }]},
        { name: 'Bloomwarden Pants', materials: [{ name: 'Snowdrop bolt', quantity: 61 }, { name: 'spindlehemp', quantity: 1 }, { name: 'otter leather', quantity: 4 }, { name: 'steelbloom emblems', quantity: 10 }]},
        { name: 'Bloomwarden Hood', materials: [{ name: 'Snowdrop bolt', quantity: 57 }, { name: 'spindlehemp', quantity: 1 }, { name: 'otter leather', quantity: 3 }, { name: 'steelbloom emblems', quantity: 8 }]},
        { name: 'Petalshard Neckless', materials: [{ name: 'Epic Ruby', quantity: 9 }, { name: 'Epic Zinc', quantity: 30 }, { name: 'Heroic Zinc', quantity: 60 }, { name: 'Steelbloom emblem', quantity: 1 }, { name: 'Button push', quantity: 1 }]},
        { name: 'Petalshard Rings', materials: [{ name: 'Epic Ruby', quantity: 9 }, { name: 'Epic Zinc', quantity: 18 }, { name: 'Heroic Zinc', quantity: 48 }, { name: 'Steelbloom emblem', quantity: 1 }, { name: 'Button push', quantity: 1 }]},
        { name: 'Petalshard Earrings', materials: [{ name: 'Epic Ruby', quantity: 9 }, { name: 'Epic copper', quantity: 18 }, { name: 'Heroic copper', quantity: 48 }, { name: 'Steelbloom emblem', quantity: 1 }, { name: 'Button push', quantity: 1 }]}
    ];
    
    recipeData.forEach((recipe, index) => {
        items.push({ id: Date.now() + index, name: recipe.name, materials: recipe.materials });
    });
    saveItems();
    populateRoadmapDropdown();
    renderCalculator();
    return { success: true, message: `Successfully imported ${recipeData.length} recipes from CSV file!`, count: recipeData.length };
}

document.getElementById('import-csv-file-btn')?.addEventListener('click', () => {
    const result = autoImportFromCSV();
    displayImportResult(result);
});
