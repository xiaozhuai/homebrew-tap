class Appsideload < Formula
  desc "Generate iOS provisioning profiles, re-sign IPAs, and install them on devices"
  homepage "https://github.com/xiaozhuai/AppSideload"
  url "https://github.com/xiaozhuai/AppSideload/releases/download/v0.1.2/appsideload.tar.gz"
  sha256 "ad56de6f3e6a40ef7a37cb2e5f848263e2c1666bfc707b786be24801ec185498"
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
