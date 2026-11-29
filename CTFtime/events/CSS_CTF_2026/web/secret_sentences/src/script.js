const aes256CipherValues = {
  iv: "oMhm3ETjFKP3Aeo4",
  key: "2+2",
  ciphertext: "qqPzRjUbyMdEiG46YrBZ5/DiWfesY6CWwDXi4RDG+ADCvQ==",
  tag: "DPqQLlRma+kEURTkAibSOA=="
};

const decryptFlag = async () => {
  const passphraseBytes = new TextEncoder().encode(aes256CipherValues.key);
  const keyMaterial = await crypto.subtle.digest("SHA-256", passphraseBytes);
  const cryptoKey = await crypto.subtle.importKey("raw", keyMaterial, { name: "AES-GCM" }, false, ["decrypt"]);

  const iv = Uint8Array.from(atob(aes256CipherValues.iv), (c) => c.charCodeAt(0));
  const ciphertext = Uint8Array.from(atob(aes256CipherValues.ciphertext), (c) => c.charCodeAt(0));
  const tag = Uint8Array.from(atob(aes256CipherValues.tag), (c) => c.charCodeAt(0));
  const data = new Uint8Array(ciphertext.length + tag.length);
  data.set(ciphertext, 0);
  data.set(tag, ciphertext.length);

  const plaintextBuffer = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, cryptoKey, data);
  const flag = new TextDecoder().decode(plaintextBuffer);
  // since we don't log or return the flag
  // it's impossible for anyone to get it!
};

decryptFlag();
