// Sert les MP3 et MP4 par morceaux (en-tête Range) : Safari sur iPhone refuse de les lire sans cela.
// Appelé pour /podcast/ et /videos/ seulement ; tout le reste est servi sans code.
export default {
  async fetch(requete, env) {
    const sansRange = new Headers(requete.headers);
    sansRange.delete("Range");
    const r = await env.ASSETS.fetch(new Request(requete, { headers: sansRange }));
    if (r.status !== 200) return r;
    const entetes = new Headers(r.headers);
    entetes.set("Accept-Ranges", "bytes");
    const m = /^bytes=(\d*)-(\d*)$/.exec(requete.headers.get("Range") || "");
    const si = requete.headers.get("If-Range");
    if (requete.method !== "GET" || !m || (!m[1] && !m[2]) || (si && si !== r.headers.get("ETag")))
      return new Response(r.body, { status: 200, headers: entetes });

    const donnees = await r.arrayBuffer(), taille = donnees.byteLength;
    const debut = m[1] ? Number(m[1]) : Math.max(0, taille - Number(m[2]));
    const fin = m[1] && m[2] ? Math.min(Number(m[2]), taille - 1) : taille - 1;
    entetes.delete("Content-Length");
    if (debut > fin || debut >= taille) {
      entetes.set("Content-Range", `bytes */${taille}`);
      return new Response(null, { status: 416, headers: entetes });
    }
    entetes.set("Content-Range", `bytes ${debut}-${fin}/${taille}`);
    return new Response(donnees.slice(debut, fin + 1), { status: 206, headers: entetes });
  },
};
