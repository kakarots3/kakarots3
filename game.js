// ===================================
// GAME STATE - This stores all the game's data
// ===================================
// Think of this like the "brain" of the game - it remembers everything

let gameState = {
    // Stats track the player's condition (0-100)
    energy: 100,      // How tired you are
    credit: 50,       // Your money/reputation
    ethics: 50,       // Your moral standing

    // Game progress
    month: 1,         // Current month
    currentEvent: 'intro',  // What's happening now

    // Character relationships (0-100)
    lilyRelationship: 50,

    // Flags to remember player choices
    hasDeployedMiner: false,
    wentToMovies: false
};

// ===================================
// STORY EVENTS - The game's content
// ===================================
// Each event is an "object" with properties

const gameEvents = {
    intro: {
        text: "Welcome to your new life as a developer! You're starting your career at a tech startup. Make wise choices to balance work, ethics, and your personal life.",
        character: "👨‍💼",
        characterName: "TOM - CEO",
        choices: [
            {
                text: "START YOUR JOURNEY",
                nextEvent: "month1_event",
                effects: {}
            }
        ]
    },

    month1_event: {
        text: "Month 1: Your first day at the startup. The CEO Tom approaches you with a proposal: secretly deploy a crypto-miner in the app to make extra money. Meanwhile, Lily from HR invited you to the movies tonight.",
        character: "👨‍💼",
        characterName: "TOM - CEO",
        choices: [
            {
                text: "DEPLOY THE CRYPTO-MINER",
                type: "ethics",
                nextEvent: "deployed_miner",
                effects: {
                    energy: -20,
                    credit: 30,
                    ethics: -40,
                    lilyRelationship: -10
                }
            },
            {
                text: "GO TO THE MOVIES WITH LILY",
                type: "quality",
                nextEvent: "went_to_movies",
                effects: {
                    energy: -10,
                    credit: -5,
                    ethics: 5,
                    lilyRelationship: 20
                }
            },
            {
                text: "REFUSE BOTH AND CODE",
                type: "quality",
                nextEvent: "stayed_coding",
                effects: {
                    energy: -15,
                    credit: 10,
                    ethics: 10,
                    lilyRelationship: -5
                }
            }
        ]
    },

    deployed_miner: {
        text: "You deploy the hidden crypto-miner. Tom is pleased and gives you a bonus. However, you feel guilty and exhausted. Lily heard about it and seems disappointed.",
        character: "💰",
        characterName: "TOM - CEO",
        choices: [
            {
                text: "CONTINUE TO MONTH 2",
                nextEvent: "month2_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    went_to_movies: {
        text: "You spend the evening with Lily watching a great movie. You laugh, talk about life, and boost your morale. You return home refreshed and happy, though Tom seems less pleased with you.",
        character: "👩",
        characterName: "LILY",
        choices: [
            {
                text: "CONTINUE TO MONTH 2",
                nextEvent: "month2_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    stayed_coding: {
        text: "You politely refuse Tom's shady proposal and decline Lily's invitation. Instead, you focus on writing clean, quality code. It's a balanced choice, but you wonder if you're missing out.",
        character: "💻",
        characterName: "CODING",
        choices: [
            {
                text: "CONTINUE TO MONTH 2",
                nextEvent: "month2_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    month2_event: {
        text: "Month 2: The app is gaining users! But server costs are rising. Tom wants to cut corners on security to save money. Lily invites you to a coding workshop that could improve your skills.",
        character: "👨‍💼",
        characterName: "TOM - CEO",
        choices: [
            {
                text: "CUT SECURITY (SAVE MONEY)",
                type: "ethics",
                nextEvent: "cut_security",
                effects: {
                    energy: -10,
                    credit: 25,
                    ethics: -30,
                    lilyRelationship: -15
                }
            },
            {
                text: "ATTEND WORKSHOP WITH LILY",
                type: "quality",
                nextEvent: "attended_workshop",
                effects: {
                    energy: -15,
                    credit: -10,
                    ethics: 15,
                    lilyRelationship: 25
                }
            },
            {
                text: "IMPROVE SECURITY PROPERLY",
                type: "quality",
                nextEvent: "improved_security",
                effects: {
                    energy: -25,
                    credit: -5,
                    ethics: 25,
                    lilyRelationship: 10
                }
            }
        ]
    },

    cut_security: {
        text: "You implement weak security measures. The app saves money but users' data is at risk. You saved the company money, but at what cost? Your conscience weighs heavy.",
        character: "⚠️",
        characterName: "WARNING",
        choices: [
            {
                text: "CONTINUE TO MONTH 3",
                nextEvent: "month3_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    attended_workshop: {
        text: "The workshop is amazing! You learn new techniques and grow closer to Lily. Tom is annoyed about the expense and time off, but your skills have genuinely improved.",
        character: "👩",
        characterName: "LILY",
        choices: [
            {
                text: "CONTINUE TO MONTH 3",
                nextEvent: "month3_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    improved_security: {
        text: "You work overtime to implement proper security. It's exhausting and Tom complains about the cost, but you know users will be safe. Lily respects your dedication.",
        character: "🔒",
        characterName: "SECURITY",
        choices: [
            {
                text: "CONTINUE TO MONTH 3",
                nextEvent: "month3_event",
                effects: {
                    month: 1
                }
            }
        ]
    },

    month3_event: {
        text: "Month 3: A competitor offers you a job with double the salary! But you'd have to leave Lily and this project behind. Tom counter-offers to make you a partner, but only if you help with 'creative accounting'.",
        character: "💼",
        characterName: "DECISION TIME",
        choices: [
            {
                text: "TAKE THE NEW JOB",
                type: "quality",
                nextEvent: "new_job_ending",
                effects: {
                    energy: 10,
                    credit: 40,
                    ethics: 0,
                    lilyRelationship: -30
                }
            },
            {
                text: "BECOME PARTNER (SHADY)",
                type: "ethics",
                nextEvent: "partner_ending",
                effects: {
                    energy: -20,
                    credit: 50,
                    ethics: -50,
                    lilyRelationship: -20
                }
            },
            {
                text: "STAY HONEST, REJECT BOTH",
                type: "quality",
                nextEvent: "honest_ending",
                effects: {
                    energy: -10,
                    credit: 5,
                    ethics: 30,
                    lilyRelationship: 15
                }
            }
        ]
    },

    new_job_ending: {
        text: "You take the new job and double your salary. Life is comfortable, but you wonder what could have been with Lily. Tom's startup eventually fails without you. THE END - Money Ending",
        character: "💵",
        characterName: "SUCCESS?",
        choices: [
            {
                text: "PLAY AGAIN",
                nextEvent: "intro",
                effects: {
                    reset: true
                }
            }
        ]
    },

    partner_ending: {
        text: "You become Tom's partner but compromise your ethics. The company grows rich through shady practices. Lily leaves the company, disappointed. You're wealthy but alone. THE END - Dark Ending",
        character: "💰",
        characterName: "RICH & ALONE",
        choices: [
            {
                text: "PLAY AGAIN",
                nextEvent: "intro",
                effects: {
                    reset: true
                }
            }
        ]
    },

    honest_ending: {
        text: "You reject both offers and stay true to your values. Eventually, you and Lily start your own ethical startup together. It's hard work, but you're happy and building something meaningful. THE END - True Ending",
        character: "❤️",
        characterName: "HAPPINESS",
        choices: [
            {
                text: "PLAY AGAIN",
                nextEvent: "intro",
                effects: {
                    reset: true
                }
            }
        ]
    }
};

// ===================================
// FUNCTIONS - The game's actions
// ===================================

// This function updates the visual stat bars
function updateStats() {
    // Make sure stats don't go below 0 or above 100
    gameState.energy = Math.max(0, Math.min(100, gameState.energy));
    gameState.credit = Math.max(0, Math.min(100, gameState.credit));
    gameState.ethics = Math.max(0, Math.min(100, gameState.ethics));

    // Update the visual bars (using percentage width)
    document.getElementById('energyBar').style.width = gameState.energy + '%';
    document.getElementById('creditBar').style.width = gameState.credit + '%';
    document.getElementById('ethicsBar').style.width = gameState.ethics + '%';

    // Update the text labels
    document.getElementById('energyText').textContent = gameState.energy + '/100';
    document.getElementById('creditText').textContent = gameState.credit + '/100';
    document.getElementById('ethicsText').textContent = gameState.ethics + '/100';

    // Update month display
    document.getElementById('monthNumber').textContent = gameState.month;

    // Update debug info
    document.getElementById('debugState').textContent = gameState.currentEvent;
}

// This function displays an event and its choices
function showEvent(eventName) {
    // Get the event data from our gameEvents object
    const event = gameEvents[eventName];

    // Update the current event in game state
    gameState.currentEvent = eventName;

    // Update the story text
    document.getElementById('storyText').textContent = event.text;

    // Update character display
    document.querySelector('.character-sprite').textContent = event.character;
    document.querySelector('.character-name').textContent = event.characterName;

    // Clear old choices
    const choicesContainer = document.getElementById('choicesContainer');
    choicesContainer.innerHTML = '';

    // Create new choice buttons
    event.choices.forEach((choice, index) => {
        // Create a button element
        const button = document.createElement('button');
        button.textContent = choice.text;
        button.classList.add('choice-btn');

        // Add appropriate styling based on choice type
        if (choice.type === 'ethics') {
            button.classList.add('ethics-choice');
        } else {
            button.classList.add('quality-choice');
        }

        // Add click event to the button
        button.onclick = () => makeChoice(choice);

        // Add the button to the container
        choicesContainer.appendChild(button);
    });

    // Update stats display
    updateStats();
}

// This function handles when a player makes a choice
function makeChoice(choice) {
    // If it's the start button, show the first real event
    if (choice === 'start') {
        showEvent('month1_event');
        return;
    }

    // Check if we need to reset the game
    if (choice.effects && choice.effects.reset) {
        resetGame();
        return;
    }

    // Apply the effects of the choice to game state
    if (choice.effects) {
        // Loop through each effect and apply it
        for (let stat in choice.effects) {
            if (stat === 'month') {
                gameState.month += choice.effects[stat];
            } else if (gameState.hasOwnProperty(stat)) {
                gameState[stat] += choice.effects[stat];
            }
        }
    }

    // Update stats display with animation
    updateStats();

    // Wait a moment, then show the next event
    setTimeout(() => {
        showEvent(choice.nextEvent);
    }, 300);
}

// Reset the game to starting state
function resetGame() {
    gameState = {
        energy: 100,
        credit: 50,
        ethics: 50,
        month: 1,
        currentEvent: 'intro',
        lilyRelationship: 50,
        hasDeployedMiner: false,
        wentToMovies: false
    };

    showEvent('intro');
}

// ===================================
// GAME INITIALIZATION
// ===================================
// This runs when the page loads

// Start the game when the page is ready
document.addEventListener('DOMContentLoaded', () => {
    console.log('Game loaded! Welcome to Life Simulator');
    showEvent('intro');
});
