<script lang="ts">
    import { goto } from '$app/navigation';
    import { login } from '$lib/api';

    let username = $state('');
    let password = $state('');
    let errorMessage = $state('');
    let isLoading = $state(false);

    async function handleSubmit(event: SubmitEvent) {
        event.preventDefault();
        errorMessage = '';
        isLoading = true;

        try {
            await login(username, password);
            await goto('/');
        } catch (error) {
            errorMessage = 
                error instanceof Error
                    ? error.message
                    : 'Login fehlgeschlagen';
        } finally {
            isLoading = false;
        }
    }
</script>

<svelte:head>
    <title>Login</title>
</svelte:head>

<main class="login-page">
    <section class="login-card">
        <h1>Login</h1>
        <p>Nur für Schiedsrichter</p>

        <form onsubmit={handleSubmit}>
            <label for="username">Benutzer</label>
            <input
                id="username"
                name="username"
                type="text"
                bind:value={username}
                autocomplete="username"
                required
            />

            <label for="password">Passwort</label>
            <input
                id="password"
                name="password"
                type="password"
                bind:value={password}
                autocomplete="current-password"
                required
            />

            <button type="submit" disabled={isLoading}>
                {isLoading ? 'Wird angemeldet...' : 'Anmelden'}
            </button>
            {#if errorMessage}
                <p class="error" role="alert">{errorMessage}</p>
            {/if}
        </form>
    </section>
</main>
<style>
    .login-page {
        min-height: 100vh;
        display: grid;
        place-items: center;
        padding: 1.5rem;
        background: #f3f4f6;
    }

    .login-card {
        width: min(100%, 24rem);
        padding: 2rem;
        border-radius: 0.75rem;
        background: white;
        box-shadow: 0 8px 24px rgb(0 0 0 / 10%);
    }

    .error {
        margin: 0;
        color: #b91c1c;
    }

    form {
        display: grid;
        gap: 0.75rem;
        margin-top: 1.5rem;
    }

    input,
    button {
        padding: 0.75rem;
        font: inherit;
    }

    button {
        margin-top: 0.5rem;
        cursor: pointer;
    }
</style>