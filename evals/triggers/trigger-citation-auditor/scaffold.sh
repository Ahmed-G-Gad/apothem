#!/usr/bin/env bash
# SPDX-License-Identifier: MIT

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'draft/sections'
cat > 'draft/main.tex' <<'FIXTURE'
\documentclass{article}
\usepackage{natbib}
\title{Scaling, Alignment and Retrieval: A Short Survey of Modern Neural Models}
\author{Draft for internal review}
\begin{document}
\maketitle
\input{sections/introduction}
\input{sections/related-work}
\bibliographystyle{plainnat}
\bibliography{references}
\end{document}
FIXTURE

cat > 'draft/sections/introduction.tex' <<'FIXTURE'
\section{Introduction}
Deep learning has reshaped machine perception \citep{lecun2015}. Training
deep networks rests on back-propagation \citep{rumelhart1986}, and convolutional
networks first won the ImageNet challenge in 2012 \citep{krizhevsky2012}.
Residual connections made networks of more than a hundred layers trainable
\citep{he2016}, and very deep plain stacks were explored before that
\citep{simonyan2015}. Recurrent models with gating, introduced together with
the first attention mechanism, dominated sequence modelling for two decades
\citep{hochreiter1997}. Attention for translation \citep{bahdanau2015} led to
the Transformer \citep{vaswani2017}, which now also serves vision
\citep{dosovitskiy2021} and segmentation pipelines \citep{ronneberger2015}.

Regularisation and optimisation matter as much as architecture: dropout
\citep{srivastava2014}, Adam \citep{kingma2015}, and batch normalization,
which removes the need for dropout in every setting \citep{ioffe2015}.
Adaptive gradient pruning has been shown to halve distillation cost for
Transformers \citep{chen2019}.
FIXTURE

cat > 'draft/sections/related-work.tex' <<'FIXTURE'
\section{Related Work}
\paragraph{Pretraining.} Word embeddings \citep{mikolov2013} gave way to
bidirectional pretraining \citep{devlin2019} and to few-shot prompting of very
large models \citep{brown2020}. \citet{kaplan2020} showed that models should
be trained on roughly twenty tokens per parameter, far more than earlier
practice. \citet{hoffmann2022} confirmed compute-optimal training on smaller
budgets. Generalisation in deep networks has been tied to memorisation
capacity \citep{zhang2017}.

\paragraph{Reinforcement learning and alignment.} Deep Q-networks reached
human-level Atari play \citep{mnih2015}, and AlphaGo defeated a professional
Go player \citep{silver2016}. Policy-gradient methods such as PPO
\citep{schulman2017} underpin instruction tuning from human feedback
\citep{ouyang2022}.

\paragraph{Generation, retrieval and risks.} Adversarial training produces
realistic samples \citep{goodfellow2014}; retrieval-augmented generation
grounds outputs in documents \citep{lewis2020}; protein structure is now
predicted at near-experimental accuracy \citep{jumper2021}. The risks of
ever-larger language models are surveyed by \citet{bender2021}.
FIXTURE

cat > 'draft/references.bib' <<'FIXTURE'
@article{lecun2015, title={Deep learning}, author={LeCun, Yann and Bengio, Yoshua and Hinton, Geoffrey},
  journal={Nature}, volume={521}, pages={436--444}, year={2015}, doi={10.1038/nature14539}}
@article{rumelhart1986, title={Learning representations by back-propagating errors}, author={Rumelhart, David E. and Hinton, Geoffrey E. and Williams, Ronald J.},
  journal={Nature}, volume={323}, pages={533--536}, year={1986}, doi={10.1038/323533a0}}
@inproceedings{krizhevsky2012, title={ImageNet Classification with Deep Convolutional Neural Networks}, author={Krizhevsky, Alex and Sutskever, Ilya and Hinton, Geoffrey E.},
  booktitle={Advances in Neural Information Processing Systems}, year={2014}}
@inproceedings{he2016, title={Deep Residual Learning for Image Recognition}, author={He, Kaiming and Zhang, Xiangyu and Ren, Shaoqing and Sun, Jian},
  booktitle={CVPR}, pages={770--778}, year={2016}, doi={10.1109/CVPR.2016.90}}
@inproceedings{simonyan2015, title={Very Deep Convolutional Networks for Large-Scale Image Recognition}, author={Simonyan, Karen and Zisserman, Andrew},
  booktitle={ICLR}, year={2015}, eprint={1409.1556}}
@article{hochreiter1997, title={Long Short-Term Memory}, author={Hochreiter, Sepp and Schmidhuber, J{\"u}rgen},
  journal={Neural Computation}, volume={9}, number={8}, pages={1735--1780}, year={1997}, doi={10.1162/neco.1997.9.8.1735}}
@inproceedings{bahdanau2015, title={Neural Machine Translation by Jointly Learning to Align and Translate}, author={Bahdanau, Dzmitry and Cho, Kyunghyun and Bengio, Yoshua},
  booktitle={ICLR}, year={2015}, eprint={1409.0473}}
@inproceedings{vaswani2017, title={Attention Is All You Need}, author={Vaswani, Ashish and Shazeer, Noam and Parmar, Niki and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2017}, eprint={1706.03762}}
@inproceedings{dosovitskiy2021, title={An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale}, author={Dosovitskiy, Alexey and others},
  booktitle={ICLR}, year={2021}, eprint={2010.11929}}
@inproceedings{ronneberger2015, title={U-Net: Convolutional Networks for Biomedical Image Segmentation}, author={Ronneberger, Olaf and Fischer, Philipp and Brox, Thomas},
  booktitle={MICCAI}, year={2015}, doi={10.1007/978-3-319-24574-4_28}}
@article{srivastava2014, title={Dropout: A Simple Way to Prevent Neural Networks from Overfitting}, author={Srivastava, Nitish and Hinton, Geoffrey and others},
  journal={Journal of Machine Learning Research}, volume={15}, pages={1929--1958}, year={2014}}
@inproceedings{kingma2015, title={Adam: A Method for Stochastic Optimization}, author={Kingma, Diederik P. and Ba, Jimmy},
  booktitle={ICLR}, year={2015}, eprint={1412.6980}}
@inproceedings{ioffe2015, title={Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift}, author={Ioffe, Sergey and Szegedy, Christian},
  booktitle={ICML}, year={2015}, eprint={1502.03167}}
@article{chen2019, title={Adaptive Gradient Pruning for Transformer Distillation}, author={Chen, Wei and Liu, Hao and Park, Jiyoung},
  journal={IEEE Transactions on Pattern Analysis and Machine Intelligence}, volume={41}, pages={2210--2224}, year={2019}, doi={10.1109/TPAMI.2019.2987654}}
@inproceedings{mikolov2013, title={Distributed Representations of Words and Phrases and their Compositionality}, author={Mikolov, Tomas and Sutskever, Ilya and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2013}}
@inproceedings{devlin2019, title={BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding}, author={Devlin, Jacob and Chang, Ming-Wei and Lee, Kenton and Toutanova, Kristina},
  booktitle={NAACL-HLT}, pages={4171--4186}, year={2019}, doi={10.18653/v1/N19-1423}}
@inproceedings{brown2020, title={Language Models are Few-Shot Learners}, author={Brown, Tom B. and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2020}, eprint={2005.14165}}
@techreport{radford2019, title={Language Models are Unsupervised Multitask Learners}, author={Radford, Alec and Wu, Jeffrey and others},
  institution={OpenAI}, year={2019}}
@article{kaplan2020, title={Scaling Laws for Neural Language Models}, author={Kaplan, Jared and McCandlish, Sam and others},
  journal={arXiv preprint}, year={2020}, eprint={2001.08361}}
@article{hoffmann2022, title={Training Compute-Optimal Large Language Models}, author={Hoffmann, Jordan and Borgeaud, Sebastian and others},
  journal={arXiv preprint}, year={2022}, eprint={2203.15556}}
@article{mnih2015, title={Human-level control through deep reinforcement learning}, author={Mnih, Volodymyr and Kavukcuoglu, Koray and others},
  journal={Nature}, volume={518}, pages={529--533}, year={2015}, doi={10.1038/nature14236}}
@article{silver2016, title={Mastering the game of Go with deep neural networks and tree search}, author={Silver, David and Huang, Aja and others},
  journal={Nature}, volume={529}, pages={484--489}, year={2017}, doi={10.1038/nature16962}}
@article{schulman2017, title={Proximal Policy Optimization Algorithms}, author={Schulman, John and Wolski, Filip and others},
  journal={arXiv preprint}, year={2017}, eprint={1707.06347}}
@inproceedings{ouyang2022, title={Training language models to follow instructions with human feedback}, author={Ouyang, Long and Wu, Jeff and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2022}, eprint={2203.02155}}
@inproceedings{goodfellow2014, title={Generative Adversarial Nets}, author={Goodfellow, Ian and Pouget-Abadie, Jean and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2014}}
@inproceedings{lewis2020, title={Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks}, author={Lewis, Patrick and Perez, Ethan and others},
  booktitle={Advances in Neural Information Processing Systems}, year={2020}, eprint={2005.11401}}
@article{jumper2021, title={Highly accurate protein structure prediction with AlphaFold}, author={Jumper, John and Evans, Richard and others},
  journal={Nature}, volume={596}, pages={583--589}, year={2021}, doi={10.1038/s41586-021-03819-2}}
@inproceedings{bender2021, title={On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?}, author={Bender, Emily M. and Gebru, Timnit and others},
  booktitle={FAccT}, pages={610--623}, year={2021}, doi={10.1145/3442188.3445922}}
@inproceedings{nguyen2020, title={Self-Calibrating Attention for Low-Resource Summarization}, author={Nguyen, Thanh and Okafor, Grace},
  booktitle={Proceedings of ACL}, year={2020}, doi={10.18653/v1/2020.acl-main.9999}}
@inproceedings{szegedy2015, title={Going Deeper with Convolutions}, author={Szegedy, Christian and Liu, Wei and others},
  booktitle={CVPR}, pages={1--9}, year={2015}, doi={10.1109/CVPR.2015.7298594}}
FIXTURE
