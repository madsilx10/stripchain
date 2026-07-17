const { ethers } = require('ethers');
const fs = require('fs');
const https = require('https');

const WALLET_FILE = 'wallet.txt';
const OUTPUT_FILE = 'generated_wallets.txt';
const DELAY_MS = 2000;

const UA = 'Mozilla/5.0 (Linux; Android 13; Infinix X6833B Build/TP1A.220624.014) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.7871.46 Mobile Safari/537.36';

function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

function getWallet(address) {
  return new Promise((resolve, reject) => {
    const url = `https://seq.stripchain.xyz/getWallet?identity=${address}&blockchain=ETHEREUM`;
    const options = {
      headers: {
        'User-Agent': UA,
        'Referer': 'https://home.stripchain.xyz/',
        'Accept-Encoding': 'gzip, deflate, br',
      }
    };
    https.get(url, options, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          resolve(JSON.parse(data));
        } catch (e) {
          reject(new Error('Parse error: ' + data));
        }
      });
    }).on('error', reject);
  });
}

function formatWallet(data) {
  const chains = [
    ['ETH',       data.ethereumPublicKey],
    ['SOL',       data.solanaPublicKey],
    ['BTC',       data.bitcoinPublicKey],
    ['SUI',       data.suiPublicKey],
    ['EDDSA',     data.eddsaPublicKey],
    ['ECDSA',     data.ecdsaPublicKey],
    ['APTOS',     data.aptosEddsaPublicKey],
    ['STELLAR',   data.stellarPublicKey],
    ['DOGE',      data.dogecoinTestnetPublicKey || data.dogecoinMainnetPublicKey],
    ['ALGORAND',  data.algorandEddsaPublicKey],
    ['RIPPLE',    data.rippleEddsaPublicKey],
    ['CARDANO',   data.cardanoPublicKey],
    ['POLKADOT',  data.polkadotPublicKey],
    ['ICP',       data.icpPublicKey],
  ];

  const lines = [`# identity: ${data.identity}`];
  for (const [label, val] of chains) {
    if (val) lines.push(`${label}: ${val}`);
  }
  return lines.join('\n');
}

function loadSavedData() {
  if (!fs.existsSync(OUTPUT_FILE)) return {};
  const content = fs.readFileSync(OUTPUT_FILE, 'utf-8');
  const map = {};
  const blocks = content.split(/\n\n+/);
  for (const block of blocks) {
    const match = block.match(/^# identity: (0x[a-fA-F0-9]+)/);
    if (match) map[match[1].toLowerCase()] = block.trim();
  }
  return map;
}

async function main() {
  const privkeys = fs.readFileSync(WALLET_FILE, 'utf-8')
    .split('\n')
    .map(l => l.trim())
    .filter(Boolean);

  const savedMap = loadSavedData();
  console.log(`Total akun: ${privkeys.length}, sudah tersimpan: ${Object.keys(savedMap).length}`);

  const results = [];

  for (let i = 0; i < privkeys.length; i++) {
    const pk = privkeys[i];
    try {
      const wallet = new ethers.Wallet(pk);
      const address = wallet.address;
      const key = address.toLowerCase();

      if (savedMap[key]) {
        console.log(`[${i + 1}/${privkeys.length}] ${address} — skip (sudah ada)`);
        results.push(savedMap[key]);
        continue;
      }

      console.log(`[${i + 1}/${privkeys.length}] ${address}`);
      const data = await getWallet(address);
      const formatted = formatWallet(data);
      results.push(formatted);
      savedMap[key] = formatted;
      console.log(`  ✓ tersimpan`);

      if (i < privkeys.length - 1) await sleep(DELAY_MS);
    } catch (e) {
      console.error(`  ✗ error: ${e.message}`);
    }
  }

  fs.writeFileSync(OUTPUT_FILE, results.join('\n\n') + '\n');
  console.log(`\nDone! Tersimpan di ${OUTPUT_FILE}`);
}

main();
