const $ = (id) => document.getElementById(id);
let openProfile = null;

function csrfToken() {
  return document.cookie.match(/csrftoken=([^;]+)/)?.[1];
}

async function post(url, data = {}) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
    body: JSON.stringify(data),
  });
  const body = await res.json();
  if (!res.ok) throw new Error(body.error);
  return body;
}

function el(tag, text = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

async function refresh() {
  const { username } = await (await fetch("/api/me/")).json();
  $("status").textContent = username ? `Logged in as ${username}` : "Not logged in";
  await loadPosts();
  if (openProfile) await showProfile(openProfile);
}

async function send(url, data) {
  try {
    await post(url, data);
    await refresh();
    return true;
  } catch (err) {
    $("status").textContent = err.message;
    return false;
  }
}

async function loadPosts() {
  const { posts } = await (await fetch("/api/posts/")).json();
  $("feed").replaceChildren(...posts.map((p) => {
    const card = el("article");
    const name = el("h3", p.author);
    name.onclick = () => showProfile(p.author_id);
    card.append(name, el("p", p.content));
    p.comments.forEach((c) => card.append(el("small", `${c.author}: ${c.text}`), el("br")));

    const like = el("button", `${p.liked ? "Unlike" : "Like"} (${p.likes})`);
    like.onclick = () => send(`/api/posts/${p.id}/like/`);
    card.append(el("br"), like);
    if (!p.mine) {
      const follow = el("button", p.following ? "Unfollow" : "Follow");
      follow.onclick = () => send(`/api/users/${p.author_id}/follow/`);
      card.append(follow);
    }

    const input = el("input");
    input.placeholder = "Add a comment";
    const button = el("button", "Comment");
    button.onclick = () => send(`/api/posts/${p.id}/comments/`, { text: input.value });
    card.append(el("br"), input, button);
    return card;
  }));
}

async function showProfile(id) {
  openProfile = id;
  const u = await (await fetch(`/api/users/${id}/`)).json();
  const box = $("profile");
  box.replaceChildren(
    el("h2", u.username),
    el("p", u.bio || "No bio yet."),
    el("small", `${u.posts} posts · ${u.followers} followers · ${u.following} following`)
  );
  if (u.mine) {
    const input = el("input");
    input.value = u.bio;
    input.maxLength = 200;
    const save = el("button", "Save bio");
    save.onclick = () => send(`/api/users/${id}/`, { bio: input.value });
    box.append(el("br"), input, save);
  }
}

const form = () => ({ username: $("username").value, password: $("password").value });

$("register").onclick = () => send("/api/register/", form());
$("login").onclick = () => send("/api/login/", form());
$("logout").onclick = () => send("/api/logout/");
$("publish").onclick = async () => {
  if (await send("/api/posts/", { content: $("content").value })) $("content").value = "";
};

refresh();
