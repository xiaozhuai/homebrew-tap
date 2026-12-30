class Appsideload < Formula
  desc "Generate iOS provisioning profiles, re-sign IPAs, and install them on devices"
  homepage "https://github.com/xiaozhuai/AppSideload"
  url "https://github.com/xiaozhuai/AppSideload/releases/download/v0.1.1/appsideload.tar.gz"
  sha256 "6c5571dfaaa9a9f6677b28eea5ebf10d2b57d9fffeb485091ddcb4484fd987ab"
  head "https://github.com/xiaozhuai/AppSideload.git", branch: "master"

  livecheck do
    url :stable
    strategy :github_latest
  end

  depends_on "ios-deploy"
  depends_on :macos
  depends_on :xcode
  depends_on "zsign"

  def install
    bin.install "AppSideload"
  end

  test do
    assert_match "--provision-output", shell_output("#{bin}/AppSideload --help")
  end
end
