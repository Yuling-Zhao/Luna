# Sources

## LRZ Linux Cluster

- Root: https://doku.lrz.de/linux-cluster-10745672.html
- Initial seed: https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html

The crawler follows in-scope LRZ documentation pages under `https://doku.lrz.de/` that belong to the Linux Cluster tree. External service links are retained as page references but are not crawled.

## OpenAI Embeddings

- Embeddings guide: https://platform.openai.com/docs/guides/embeddings
- Model: `text-embedding-3-small`

Embeddings are generated explicitly by `build_embeddings.py`. Search over an existing local vector file does not call OpenAI.

## Live State

Current LRZ status, maintenance, queue load, and changing software versions require live verification.
