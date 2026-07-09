document.addEventListener('DOMContentLoaded', () => {
    // Hide Loading Screen
    const loadingScreen = document.getElementById('loadingScreen');
    if (loadingScreen) {
        setTimeout(() => {
            loadingScreen.classList.add('hidden');
        }, 600);
    }

    // Toggle forms
    const showSignUp = document.getElementById('showSignUp');
    const showSignIn = document.getElementById('showSignIn');
    const signInBox = document.getElementById('signInBox');
    const signUpBox = document.getElementById('signUpBox');

    if (showSignUp && showSignIn && signInBox && signUpBox) {
        showSignUp.addEventListener('click', (e) => {
            e.preventDefault();
            signInBox.classList.add('hidden');
            signUpBox.classList.remove('hidden');
        });

        showSignIn.addEventListener('click', (e) => {
            e.preventDefault();
            signUpBox.classList.add('hidden');
            signInBox.classList.remove('hidden');
        });
    }

    // Avatar Selection highlight
    const avatarLabels = document.querySelectorAll('.avatar-label');
    avatarLabels.forEach(label => {
        const input = label.querySelector('input[type="radio"]');
        if (input) {
            input.addEventListener('change', () => {
                avatarLabels.forEach(l => l.classList.remove('selected'));
                if (input.checked) {
                    label.classList.add('selected');
                }
            });
        }
    });
});
