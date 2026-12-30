class Appsideload < Formula
  desc "Generate iOS provisioning profiles, re-sign IPAs, and install them on devices"
  homepage "https://github.com/xiaozhuai/AppSideload"
  url "https://github.com/xiaozhuai/AppSideload/releases/download/v0.1.0/appsideload.tar.gz"
  sha256 "568c319ad8584572548370ad9a16f13dd0c27b167df0b7cc61edc234d698713c"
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
