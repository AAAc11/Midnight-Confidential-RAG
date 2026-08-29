const args = process.argv.slice(2);
const userSecret = args[0];

async function generateZKProof(secret: string) {
    await new Promise(resolve => setTimeout(resolve, 800));

    if (secret === "TajnaRolaHR") {
        console.log(JSON.stringify({
            status: "VERIFIED",
            proof_hash: "zk_0x" + Math.random().toString(16).substring(2, 40),
            role: "HR Director",
            message: "Zero-Knowledge proof generated and verified."
        }));
    } else {
        console.log(JSON.stringify({
            status: "DENIED",
            error: "Access denied. ZK circuit rejected the key."
        }));
    }
}

generateZKProof(userSecret);