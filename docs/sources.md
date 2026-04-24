# Sources

## LRZ Linux Cluster

- Root: https://doku.lrz.de/linux-cluster-10745672.html
- Initial seed: https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- Example referenced page: https://doku.lrz.de/faq-conda-mamba-and-python-virtual-environment-on-lrz-hpc-clusters-41616204.html

The crawler follows in-scope LRZ documentation pages under `https://doku.lrz.de/` that belong to the Linux Cluster tree. External service links are retained as page references but are not crawled.

## OpenAI Embeddings

- Embeddings guide: https://platform.openai.com/docs/guides/embeddings
- Model: `text-embedding-3-small`

Document embeddings are generated explicitly by `build_embeddings.py`. Keyword search over the local corpus does not call OpenAI. Semantic and hybrid search embed the query with OpenAI before comparing it to local document vectors.

## Live State

Current LRZ status, maintenance, queue load, and changing software versions require live verification.
